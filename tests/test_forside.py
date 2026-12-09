"""Forsidens lead: featured/long read kun på udgivelsesdagen (Europe/Copenhagen)."""
import datetime as dt
import unittest

import build


class _Art:
    def __init__(self, date, featured=False):
        self.date = date if date.tzinfo else date.replace(tzinfo=build.TZ)
        self.featured = featured


def _cph(y, m, d, hh=8, mm=0):
    return dt.datetime(y, m, d, hh, mm, tzinfo=build.TZ)


class ForsideLeadTests(unittest.TestCase):
    def test_featured_er_lead_paa_udgivelsesdagen(self):
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        nyere = _Art(_cph(2026, 12, 6, 15, 0))
        lead = build.forside_lead([nyere, longread], now=_cph(2026, 12, 6, 18, 0))
        self.assertIs(lead, longread)

    def test_featured_er_ikke_lead_dagen_efter(self):
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        nyeste = _Art(_cph(2026, 12, 7, 8, 0))
        lead = build.forside_lead([nyeste, longread], now=_cph(2026, 12, 7, 0, 15))
        self.assertIs(lead, nyeste)

    def test_tre_dage_gammel_featured_viger_for_nyeste(self):
        """Den gamle 3-dages-regel lod en featured fra 6.12. stadig lede 9.12."""
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        nyeste = _Art(_cph(2026, 12, 9, 7, 30))
        lead = build.forside_lead([nyeste, longread], now=_cph(2026, 12, 9, 8, 0))
        self.assertIs(lead, nyeste)

    def test_featured_uden_nyere_artikel_er_lead_som_nyeste(self):
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        aeldre = _Art(_cph(2026, 12, 5, 12, 0))
        lead = build.forside_lead([longread, aeldre], now=_cph(2026, 12, 7, 0, 15))
        self.assertIs(lead, longread)

    def test_longread_falder_tilbage_i_kronologisk_orden(self):
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        mellem = _Art(_cph(2026, 12, 7, 8, 0))
        nyeste = _Art(_cph(2026, 12, 8, 8, 0))
        arts = [nyeste, mellem, longread]
        lead = build.forside_lead(arts, now=_cph(2026, 12, 8, 12, 0))
        rest = [a for a in arts if a is not lead]
        self.assertIs(lead, nyeste)
        self.assertEqual(rest, [mellem, longread])

    def test_skift_ved_midnat_koebenhavn(self):
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        nyhed = _Art(_cph(2026, 12, 6, 18, 0))
        self.assertIs(build.forside_lead([nyhed, longread], now=_cph(2026, 12, 6, 23, 50)), longread)
        self.assertIs(build.forside_lead([nyhed, longread], now=_cph(2026, 12, 7, 0, 10)), nyhed)

    def test_vinter_og_sommer_mod_utc(self):
        """23:15 UTC er efter midnat både i CET og CEST; 22:15 UTC er kun efter midnat i CEST."""
        longread = _Art(_cph(2026, 12, 6, 9, 0), featured=True)
        nyhed = _Art(_cph(2026, 12, 6, 18, 0))
        # 22:15 UTC 6. dec er 23:15 CET — stadig udgivelsesdagen.
        foer = dt.datetime(2026, 12, 6, 22, 15, tzinfo=dt.timezone.utc)
        self.assertIs(build.forside_lead([nyhed, longread], now=foer), longread)
        # 23:15 UTC 6. dec er 00:15 CET 7. dec.
        efter = dt.datetime(2026, 12, 6, 23, 15, tzinfo=dt.timezone.utc)
        self.assertIs(build.forside_lead([nyhed, longread], now=efter), nyhed)

        sommer_lr = _Art(_cph(2026, 7, 1, 10, 0), featured=True)
        sommer_ny = _Art(_cph(2026, 7, 1, 18, 0))
        # 22:15 UTC 1. juli er 00:15 CEST 2. juli.
        sommer = dt.datetime(2026, 7, 1, 22, 15, tzinfo=dt.timezone.utc)
        self.assertIs(build.forside_lead([sommer_ny, sommer_lr], now=sommer), sommer_ny)


if __name__ == "__main__":
    unittest.main()

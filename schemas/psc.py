from pydantic import Field

from schemas.common import PublicModel
from schemas.geography import Geography


class PSCMatch(PublicModel):
    psc: str
    municipality: str
    municipalityCode: str
    district: str
    districtCode: str
    region: str
    regionCode: str
    country: str
    geography: Geography | None = Field(default=None, description="Only present with include=geography and a resolvable local reference.")


class PSCLookup(PSCMatch):
    matchCount: int = Field(description="Number of flat logical matches, equal to len(matches).")
    matches: list[PSCMatch]


class Coverage(PublicModel):
    count: int
    percentage: float


class GeographyCoverage(PublicModel):
    municipalityCode: Coverage
    regionCode: Coverage
    districtCode: Coverage


class PSCSource(PublicModel):
    name: str
    licenceStatus: str


class PSCStats(PublicModel):
    recordCount: int
    uniquePscCount: int
    multiMatchPscCount: int
    geographyCoverage: GeographyCoverage
    coverage: str = Field(description="Partial coverage of postal codes; statistics describe this occurrence snapshot only.")
    source: PSCSource

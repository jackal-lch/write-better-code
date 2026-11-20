"""Rule identity at the boundary between pack-local IDs and project evidence."""
from typing import NamedTuple


class RuleIdentity(NamedTuple):
    pack_id: str
    pack_version: str
    rule_id: str
    scope: str

    @classmethod
    def baseline(cls, pack, rule_id):
        return cls(pack["id"], pack["version"], rule_id, ".")

    @classmethod
    def obligation(cls, row):
        return cls(row["pack_id"], row["pack_version"], row["id"], row["scope"])

    @classmethod
    def assessment(cls, row, baseline, schema_version):
        if schema_version == 1:
            return cls.baseline(baseline, row["id"])
        return cls.obligation(row)

    def origin(self):
        return {"pack_id": self.pack_id, "pack_version": self.pack_version, "scope": self.scope}

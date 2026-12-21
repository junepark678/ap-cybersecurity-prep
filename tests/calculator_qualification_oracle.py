"""Export Decimal oracle values for the browser qualification."""
import json
from decimal import localcontext

import calculus_contract_oracle as calculus
import test_calculator_corpus as scalar
import test_calculus_contract_corpus as contract
import test_graph_points_corpus as points
import test_graph_relations_corpus as relations


def main():
    data = {}
    with localcontext() as ctx:
        ctx.prec = 100
        records = json.loads(scalar.CORPUS.read_text(encoding="utf-8"))
        scalar.assert_pinned_corpus(records)
        data["scalar"] = {
            row["id"]: {key: str(value) for key, value in scalar.positive_value(row).items()}
            for row in records if "error" not in row["expected"]
        }
    data["calculus"] = {
        row["id"]: str(calculus.evaluate(row["oracle"]))
        for row in contract.load() if "oracle" in row
    }
    for suite, oracle in [("points", points), ("relations", relations)]:
        with localcontext() as ctx:
            ctx.prec = 60
            records = json.loads(oracle.CORPUS.read_text(encoding="utf-8"))["records"]
            data[suite] = {
                row["name"]: [
                    {axis: str(oracle.closed(point[axis])) for axis in ("x", "y")}
                    for point in row["points"]
                ]
                for row in records
            }
    with localcontext() as ctx:
        ctx.prec = 60
        records = json.loads(points.CORPUS.read_text(encoding="utf-8"))["records"]
        data["noteCoordinates"] = {
            row["name"]: [
                {key: float(points.closed(note[key])) for key in ("from", "to", "y", "at")
                 if key in note}
                for note in row["notes"]
            ]
            for row in records
        }
    records = json.loads(relations.CORPUS.read_text(encoding="utf-8"))["records"]
    data["samples"] = {
        row["name"]: [
            {axis: float(relations.closed(sample[axis])) for axis in ("x", "y")}
            for sample in row["inside"]
        ]
        for row in records
    }
    print(json.dumps(data))


if __name__ == "__main__":
    main()

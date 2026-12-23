from .base import Check, CheckContext, CheckResult, status_for


class BearingCheck(Check):
    def evaluate(self, ctx: CheckContext) -> CheckResult:
        worst = max(ctx.footings, key=lambda f: f.max_pressure)
        limit = ctx.soil.allowable_bearing_kpa
        return CheckResult(
            "bearing",
            "Presión máxima en el suelo",
            worst.max_pressure,
            limit,
            "kPa",
            status_for(worst.max_pressure, limit),
            f"zapata del nodo {worst.node_id}",
        )

from dataclasses import dataclass

HOLD = (0.1, 0.8)
GAP = (0.3, 1.0)
SWITCH = 0.4
KINDS = {"letters": 0.46, "clean": 0.2, "bounce": 0.14, "freeze": 0.1, "jump": 0.1}


@dataclass(frozen=True)
class Cut:
    start: float
    end: float


@dataclass(frozen=True)
class Moment:
    kind: str
    offset: int = 0


def plan_cuts(seconds, rng, hold=HOLD, gap=GAP):
    cuts = []
    now = 0.0
    while True:
        now += rng.uniform(*gap)
        if now >= seconds:
            return cuts
        end = min(now + rng.uniform(*hold), seconds)
        cuts.append(Cut(now, end))
        now = end


def plan_moments(cuts, fps, rng, reach):
    moments = {}
    names = list(KINDS)
    weights = [KINDS[name] for name in names]
    span = max(1, round(SWITCH * fps))
    for cut in cuts:
        first, last = round(cut.start * fps), round(cut.end * fps)
        previous = None
        for begin in range(first, last, span):
            options = [weight if name != previous else 0 for name, weight in zip(names, weights)]
            kind = rng.choice(names, p=[option / sum(options) for option in options])
            previous = kind
            back = int(rng.integers(reach // 3, reach + 1))
            for index in range(begin, min(begin + span, last)):
                offset = 0
                if kind == "freeze":
                    offset = -min(index - begin, reach)
                elif kind == "jump":
                    offset = -back
                elif kind == "bounce":
                    offset = -min(index - begin + (3 if (index - begin) // 2 % 2 else 0), reach)
                moments[index] = Moment(str(kind), offset)
    return moments

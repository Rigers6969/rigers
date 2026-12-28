"""Kit for shader videos: build(INFO, WORDS, BOOMS, ...) returns params, hud, fx and sound.
INFO: shot -> (label, value, small line, colour, word it appears on or None). WORDS: shot -> word whose time (seconds into the shot) goes to P[0] in the shader."""
WHITE = (255, 255, 255)
YEL, RED, GRN, CYA, ORA = (255, 212, 0), (255, 72, 64), (90, 235, 130), (110, 225, 255), (255, 150, 60)


def build(INFO, WORDS, BOOMS, EXTRA=lambda ctx: []):
    def at(ctx, shot, word):
        """Time of the word inside this shot (a word can be said twice in a video)."""
        try:
            return min(max(ctx.w(word), shot.start), shot.end)
        except Exception:
            return shot.start

    def params(k, shot, ctx):
        return [at(ctx, shot, WORDS[shot.id]) - shot.start if shot.id in WORDS else 0], []

    def hud(k, shot, t, T, ctx):
        if shot.id not in INFO or (INFO[shot.id][4] and T < at(ctx, shot, INFO[shot.id][4]) - .1):
            return None
        a, b, c, col, _ = INFO[shot.id]
        return dict(label=a, value=b, sub=c, color=col, vcolor=WHITE, size=96 if len(b) > 12 else 108 if len(b) > 10 else 130)

    def fx(ctx):
        L = [ctx.w(w) for w in BOOMS]
        return {"shake": [(a, .9) for a in L], "flash": [(a, .15) for a in L[:2]]}

    def sound(ctx):
        ev = [("whoosh", max(s.start - .05, .05)) for s in ctx.shots]
        for w in BOOMS:
            ev += [("boom", ctx.w(w), .9, 46)]
        return ev + list(EXTRA(ctx))

    return dict(params=params, hud=hud, fx=fx, sound=sound)

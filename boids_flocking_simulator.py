"""Boids: emergent flocking from separation, alignment, cohesion."""
import math
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT = 70.0, 30.0

@dataclass
class Boid:
    x: float; y: float; vx: float; vy: float
    @property
    def speed(self): return math.hypot(self.vx, self.vy)
    def limit_speed(self, lo=0.6, hi=1.6):
        s = self.speed or 1.0
        target = max(lo, min(hi, s))
        self.vx *= target / s; self.vy *= target / s

@dataclass
class Flock:
    count: int = 40
    seed: int = 2
    boids: list = field(default_factory=list)
    def __post_init__(self):
        rng = random.Random(self.seed)
        self.boids = [Boid(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
                           rng.uniform(-1, 1), rng.uniform(-1, 1))
                      for _ in range(self.count)]
    def neighbours(self, boid, radius=9.0):
        return [b for b in self.boids if b is not boid
                and math.hypot(b.x - boid.x, b.y - boid.y) < radius]
    def step(self, w_sep=1.4, w_ali=0.7, w_coh=0.5):
        for boid in self.boids:
            near = self.neighbours(boid)
            ax = ay = 0.0
            if near:
                # Separation: steer away from close neighbours.
                for other in near:
                    d = max(0.4, math.hypot(boid.x - other.x, boid.y - other.y))
                    if d < 4.0:
                        ax += (boid.x - other.x) / d * w_sep
                        ay += (boid.y - other.y) / d * w_sep
                # Alignment: match average heading.
                ax += (sum(b.vx for b in near) / len(near) - boid.vx) * w_ali * 0.2
                ay += (sum(b.vy for b in near) / len(near) - boid.vy) * w_ali * 0.2
                # Cohesion: drift toward the local centre.
                ax += (sum(b.x for b in near) / len(near) - boid.x) * w_coh * 0.02
                ay += (sum(b.y for b in near) / len(near) - boid.y) * w_coh * 0.02
            # Soft walls keep the flock in view.
            if boid.x < 6: ax += 0.25
            if boid.x > WIDTH - 6: ax -= 0.25
            if boid.y < 4: ay += 0.25
            if boid.y > HEIGHT - 4: ay -= 0.25
            boid.vx += ax * 0.25; boid.vy += ay * 0.25
            boid.limit_speed()
        for boid in self.boids:
            boid.x = max(0, min(WIDTH, boid.x + boid.vx))
            boid.y = max(0, min(HEIGHT, boid.y + boid.vy))
    def centre(self):
        return (sum(b.x for b in self.boids) / len(self.boids),
                sum(b.y for b in self.boids) / len(self.boids))
    def spread(self):
        cx, cy = self.centre()
        return sum(math.hypot(b.x - cx, b.y - cy) for b in self.boids) / len(self.boids)
    def alignment(self):
        """1.0 = perfectly aligned headings, 0 = random."""
        mx = sum(b.vx / b.speed for b in self.boids) / len(self.boids)
        my = sum(b.vy / b.speed for b in self.boids) / len(self.boids)
        return math.hypot(mx, my)
    def render(self):
        grid = [[" "] * int(WIDTH) for _ in range(int(HEIGHT))]
        for b in self.boids:
            grid[min(int(HEIGHT)-1,int(b.y))][min(int(WIDTH)-1,int(b.x))] = ">"
        return "\n".join("".join(r).rstrip() for r in grid)

if __name__ == "__main__":
    flock = Flock(count=42, seed=2)
    print(f"Start: spread={flock.spread():.1f} alignment={flock.alignment():.2f}")
    for step in range(1, 161):
        flock.step()
        if step % 40 == 0:
            print(f"Step {step:>3}: spread={flock.spread():.1f} "
                  f"alignment={flock.alignment():.2f}")
    print(flock.render())

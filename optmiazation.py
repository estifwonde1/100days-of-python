import numpy as np
from typing import Callable, Tuple, Optional, List


# ==========================================
# 1. GRADIENT-BASED OPTIMIZERS (First-Order)
# ==========================================

def gradient_descent(
    grad_fn: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    lr: float = 0.01,
    max_iter: int = 1000,
    tol: float = 1e-6
) -> Tuple[np.ndarray, List[np.ndarray]]:
    """Standard Vanilla Gradient Descent."""
    x = np.array(x0, dtype=float)
    history = [x.copy()]

    for _ in range(max_iter):
        grad = grad_fn(x)
        if np.linalg.norm(grad) < tol:
            break
        x -= lr * grad
        history.append(x.copy())

    return x, history


def momentum_gd(
    grad_fn: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    lr: float = 0.01,
    beta: float = 0.9,
    max_iter: int = 1000,
    tol: float = 1e-6
) -> Tuple[np.ndarray, List[np.ndarray]]:
    """Gradient Descent with Classical Momentum."""
    x = np.array(x0, dtype=float)
    v = np.zeros_like(x)
    history = [x.copy()]

    for _ in range(max_iter):
        grad = grad_fn(x)
        if np.linalg.norm(grad) < tol:
            break
        v = beta * v + (1 - beta) * grad
        x -= lr * v
        history.append(x.copy())

    return x, history


def adam(
    grad_fn: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    lr: float = 0.01,
    beta1: float = 0.9,
    beta2: float = 0.999,
    eps: float = 1e-8,
    max_iter: int = 1000,
    tol: float = 1e-6
) -> Tuple[np.ndarray, List[np.ndarray]]:
    """Adaptive Moment Estimation (Adam)."""
    x = np.array(x0, dtype=float)
    m = np.zeros_like(x)
    v = np.zeros_like(x)
    history = [x.copy()]

    for t in range(1, max_iter + 1):
        grad = grad_fn(x)
        if np.linalg.norm(grad) < tol:
            break

        m = beta1 * m + (1 - beta1) * grad
        v = beta2 * v + (1 - beta2) * (grad ** 2)

        # Bias correction
        m_hat = m / (1 - beta1 ** t)
        v_hat = v / (1 - beta2 ** t)

        x -= lr * m_hat / (np.sqrt(v_hat) + eps)
        history.append(x.copy())

    return x, history


# ==========================================
# 2. SECOND-ORDER OPTIMIZER
# ==========================================

def newtons_method(
    grad_fn: Callable[[np.ndarray], np.ndarray],
    hess_fn: Callable[[np.ndarray], np.ndarray],
    x0: np.ndarray,
    max_iter: int = 100,
    tol: float = 1e-6
) -> Tuple[np.ndarray, List[np.ndarray]]:
    """Newton's Method using exact Hessian inverse."""
    x = np.array(x0, dtype=float)
    history = [x.copy()]

    for _ in range(max_iter):
        grad = grad_fn(x)
        if np.linalg.norm(grad) < tol:
            break
        hess = hess_fn(x)
        step = np.linalg.solve(hess, grad)
        x -= step
        history.append(x.copy())

    return x, history


# ==========================================
# 3. GLOBAL / DERIVATIVE-FREE METAHEURISTICS
# ==========================================

def simulated_annealing(
    obj_fn: Callable[[np.ndarray], float],
    bounds: List[Tuple[float, float]],
    initial_temp: float = 100.0,
    cooling_rate: float = 0.99,
    step_size: float = 0.5,
    max_iter: int = 2000
) -> Tuple[np.ndarray, float]:
    """Simulated Annealing for non-convex / non-differentiable functions."""
    low = np.array([b[0] for b in bounds])
    high = np.array([b[1] for b in bounds])

    current_x = np.random.uniform(low, high)
    current_cost = obj_fn(current_x)
    best_x, best_cost = current_x.copy(), current_cost
    temp = initial_temp

    for _ in range(max_iter):
        candidate_x = current_x + np.random.normal(0, step_size, size=len(bounds))
        candidate_x = np.clip(candidate_x, low, high)
        candidate_cost = obj_fn(candidate_x)

        delta = candidate_cost - current_cost
        if delta < 0 or np.random.rand() < np.exp(-delta / temp):
            current_x, current_cost = candidate_x, candidate_cost
            if candidate_cost < best_cost:
                best_x, best_cost = candidate_x.copy(), candidate_cost

        temp *= cooling_rate

    return best_x, best_cost


def particle_swarm_optimization(
    obj_fn: Callable[[np.ndarray], float],
    bounds: List[Tuple[float, float]],
    num_particles: int = 30,
    w: float = 0.5,
    c1: float = 1.5,
    c2: float = 1.5,
    max_iter: int = 200
) -> Tuple[np.ndarray, float]:
    """Particle Swarm Optimization (PSO)."""
    dim = len(bounds)
    low = np.array([b[0] for b in bounds])
    high = np.array([b[1] for b in bounds])

    pos = np.random.uniform(low, high, size=(num_particles, dim))
    vel = np.zeros((num_particles, dim))

    p_best_pos = pos.copy()
    p_best_val = np.array([obj_fn(p) for p in pos])

    g_best_idx = np.argmin(p_best_val)
    g_best_pos = p_best_pos[g_best_idx].copy()
    g_best_val = p_best_val[g_best_idx]

    for _ in range(max_iter):
        r1 = np.random.rand(num_particles, dim)
        r2 = np.random.rand(num_particles, dim)

        vel = w * vel + c1 * r1 * (p_best_pos - pos) + c2 * r2 * (g_best_pos - pos)
        pos = np.clip(pos + vel, low, high)

        vals = np.array([obj_fn(p) for p in pos])
        improved = vals < p_best_val
        p_best_pos[improved] = pos[improved]
        p_best_val[improved] = vals[improved]

        min_idx = np.argmin(p_best_val)
        if p_best_val[min_idx] < g_best_val:
            g_best_val = p_best_val[min_idx]
            g_best_pos = p_best_pos[min_idx].copy()

    return g_best_pos, g_best_val


# ==========================================
# EXAMPLE USAGE (Rosenbrock & Rastrigin)
# ==========================================
if __name__ == "__main__":
    # 1. Convex Quadratic Bowl: f(x, y) = (x - 3)^2 + (y + 2)^2
    grad_bowl = lambda x: np.array([2 * (x[0] - 3), 2 * (x[1] + 2)])
    hess_bowl = lambda x: np.array([[2.0, 0.0], [0.0, 2.0]])

    sol_gd, _ = gradient_descent(grad_bowl, x0=np.array([0.0, 0.0]), lr=0.1)
    sol_adam, _ = adam(grad_bowl, x0=np.array([0.0, 0.0]), lr=0.1)
    sol_newton, _ = newtons_method(grad_bowl, hess_bowl, x0=np.array([0.0, 0.0]))

    print(f"GD Solution:     {np.round(sol_gd, 4)}")
    print(f"Adam Solution:   {np.round(sol_adam, 4)}")
    print(f"Newton Solution: {np.round(sol_newton, 4)}")

    # 2. Non-Convex Rastrigin Function (Global min at [0, 0])
    def rastrigin(x):
        return 10 * len(x) + np.sum(x**2 - 10 * np.cos(2 * np.pi * x))

    bounds = [(-5.12, 5.12), (-5.12, 5.12)]
    sol_sa, cost_sa = simulated_annealing(rastrigin, bounds)
    sol_pso, cost_pso = particle_swarm_optimization(rastrigin, bounds)

    print(f"SA Global Min:   {np.round(sol_sa, 4)} (Cost: {cost_sa:.4f})")
    print(f"PSO Global Min:  {np.round(sol_pso, 4)} (Cost: {cost_pso:.4f})")

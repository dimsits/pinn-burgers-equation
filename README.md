# Solving Burgers' Equation Using Physics-Informed Neural Networks

A final project for **CS 4103 — Intelligent Systems** implementing a continuous-time Physics-Informed Neural Network (PINN) in PyTorch to solve the viscous 1D Burgers' equation.

---

## Equation Being Solved

```
u_t + u * u_x - nu * u_xx = 0

  x in [-1, 1],  t in [0, 1],  nu = 0.01 / pi

Initial condition:   u(0, x) = -sin(pi * x)
Boundary conditions: u(t, -1) = 0,  u(t, 1) = 0
```

The network takes `(t, x)` as input and outputs `u(t, x)`. PyTorch autograd is used to compute `u_t`, `u_x`, and `u_xx` so that the PDE residual can be included directly in the loss.

---

## Implementation

All code lives in a single, self-contained Jupyter notebook:

```
PINN_Burgers_Equation_Final_Project.ipynb
```

The notebook is organized into 14 sections with explanatory Markdown and runnable code cells covering: mathematical background, network architecture, automatic differentiation, training, and visualization.

---

## Setup

```bash
pip install -r requirements.txt
```

Python 3.9+ is recommended. A CUDA-capable GPU is optional — the notebook runs on CPU in ~5–10 minutes.

---

## Running the Notebook

```bash
jupyter notebook PINN_Burgers_Equation_Final_Project.ipynb
```

or

```bash
jupyter lab PINN_Burgers_Equation_Final_Project.ipynb
```

Run all cells top-to-bottom. The notebook is fully self-contained.

---

## Expected Outputs

After a complete run the following files will be created:

| Path | Description |
|------|-------------|
| `outputs/figures/loss_history.png` | Training loss curves (log scale) |
| `outputs/figures/solution_heatmap.png` | u(t, x) over the full domain |
| `outputs/figures/time_slices.png` | u(x) at t = 0, 0.25, 0.5, 0.75, 1.0 |
| `outputs/figures/ic_fit.png` | Model vs. exact initial condition |
| `outputs/figures/residual_heatmap.png` | PDE residual magnitude over domain |
| `outputs/checkpoints/pinn_burgers_model.pt` | Saved model state dict |
| `outputs/logs/loss_history.csv` | Per-epoch loss components |

---

## Training Data

No experimental dataset is used. Training points are generated synthetically from the mathematical problem definition:

- **Initial condition points** — sampled at `t = 0` with known `u = -sin(pi * x)`
- **Boundary condition points** — sampled at `x = ±1` with known `u = 0`
- **Collocation points** — random interior points `(t, x)` where the PDE residual is minimized

This is the standard PINN training procedure described in Raissi et al. (2019).

---

## Article Basis

> Raissi, M., Perdikaris, P., & Karniadakis, G. E. (2019).
> **Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations.**
> *Journal of Computational Physics*, 378, 686–707.
> https://doi.org/10.1016/j.jcp.2018.10.045

---

## License

MIT — see `LICENSE`.

# MFO vs GOA Benchmark Optimization

## Abstract
This application provides a complete, interactive comparison of Moth-Flame Optimization (MFO) and the Grasshopper Optimization Algorithm (GOA) on eight standard benchmark functions. Both algorithms execute real numerical position updates in a FastAPI/Python backend and stream reproducible simulation frames to a React/TypeScript dashboard.

## Algorithms
MFO uses sorted flame positions and a logarithmic spiral \(S(M,F)=D e^{bt}\cos(2\pi t)+F\), with an iteration-dependent reduction in flame count.

GOA applies social attraction and repulsion \(s(r)=f e^{-r/l}-e^{-r}\), target attraction, and a decreasing coefficient \(c=c_{\max}-i(c_{\max}-c_{\min})/N\).

## Benchmark functions
Sphere, Rosenbrock, Schwefel 2.22, Rastrigin, Ackley, Griewank, Schwefel 2.26 and Zakharov are implemented with standard bounds and known optima. Exact equations and difficulty descriptions are available in the application's Benchmark Functions section and backend module.

## Architecture
- React 19 + Vite + TypeScript + Plotly
- FastAPI + NumPy/SciPy/Pandas
- Matched initial populations and deterministic seeds
- REST endpoints for live frames and comparative experiments
- CSV and JSON export in the dashboard

## Installation
### Windows
```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
set "PATH=C:\Program Files\nodejs;%PATH%"
npm.cmd --prefix frontend install
start.bat
```

Open `http://localhost:5173`. The backend is available at `http://127.0.0.1:8000`.

## Validation
```bat
.venv\Scripts\python -m pytest backend/tests -q
cd frontend
npm.cmd run build
```

## References
- Mirjalili, S. (2015). Moth-Flame Optimization Algorithm: A Novel Nature-Inspired Heuristic Paradigm.
- Saremi, S., Mirjalili, S., & Lewis, A. (2017). Grasshopper Optimisation Algorithm: Theory and Application.

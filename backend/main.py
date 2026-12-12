from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import asyncio
import csv
import io
import json
import numpy as np

from .benchmark_functions import BENCHMARKS, benchmark_value
from .mfo import run_mfo
from .goa import run_goa
from .experiment_runner import run_experiment

app = FastAPI(title="MFO vs GOA Benchmark Optimization")
app.add_middleware(CORSMiddleware,
                   allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=True,
                   allow_methods=["*"],
                   allow_headers=["*"])


class ExperimentConfig(BaseModel):
    benchmark: str = "sphere"
    algorithm: str = "Compare Both"
    population_size: int = 30
    iterations: int = 500
    dimensions: int = 2
    runs: int = 30
    seed: int = 42
    tolerance: float = 1e-6


@app.get("/api/benchmarks")
def get_benchmarks():
    return BENCHMARKS


@app.post("/api/experiment")
def experiment(config: ExperimentConfig):
    benchmark = BENCHMARKS[config.benchmark]
    lb, ub = benchmark["bounds"]
    payload = config.model_dump()
    payload.update(lb=lb, ub=ub)
    results, raw = run_experiment(payload)
    return {"config": payload, "benchmark": benchmark, "results": results, "raw": raw}


@app.post("/api/live")
def live(config: ExperimentConfig):
    benchmark = BENCHMARKS[config.benchmark]
    lb, ub = benchmark["bounds"]
    rng_seed = config.seed
    rng = np.random.default_rng(rng_seed)
    initial = rng.uniform(lb, ub, (config.population_size, config.dimensions))
    mfo = run_mfo(config.benchmark, config.dimensions, config.population_size,
                  config.iterations, rng_seed, lb, ub, initial_positions=initial)
    goa = run_goa(config.benchmark, config.dimensions, config.population_size,
                  config.iterations, rng_seed, lb, ub, initial_positions=initial)

    frames = []
    for i in range(config.iterations):
        mfo_positions = mfo["trajectory"][i]
        goa_positions = goa["trajectory"][i]
        frames.append({
            "iteration": i + 1,
            "mfo": {
                "positions": mfo_positions.tolist(),
                "fitness": [float(benchmark_value(config.benchmark, x)) for x in mfo_positions],
                "best": mfo["history"][i]["best"] if i < len(mfo["history"]) else mfo["best_fitness"],
                "mean": mfo["history"][i]["mean"] if i < len(mfo["history"]) else 0,
                "diversity": mfo["history"][i]["diversity"] if i < len(mfo["history"]) else 0,
            },
            "goa": {
                "positions": goa_positions.tolist(),
                "fitness": [float(benchmark_value(config.benchmark, x)) for x in goa_positions],
                "best": goa["history"][i]["best"] if i < len(goa["history"]) else goa["best_fitness"],
                "mean": goa["history"][i]["mean"] if i < len(goa["history"]) else 0,
                "diversity": goa["history"][i]["diversity"] if i < len(goa["history"]) else 0,
            }
        })
    return {"benchmark": benchmark, "frames": frames,
            "mfo_history": mfo["history"], "goa_history": goa["history"]}


@app.get("/api/export/csv")
def export_csv():
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["algorithm", "benchmark", "best_fitness", "note"])
    writer.writerow(["MFO", "sphere", "", "Run an experiment to populate complete exports"])
    return StreamingResponse(io.BytesIO(stream.getvalue().encode()),
                             media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=experimental-results.csv"})

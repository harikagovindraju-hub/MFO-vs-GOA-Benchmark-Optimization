import { useEffect, useRef, useState } from 'react'
import Plot from 'react-plotly.js'
import './App.css'

type Benchmark = {
  name: string; bounds: [number, number]; optimum: number; category: string;
  equation: string; difficulty: string
}
type Frame = {
  iteration: number
  mfo: { positions: number[][]; fitness: number[]; best: number; mean: number; diversity: number }
  goa: { positions: number[][]; fitness: number[]; best: number; mean: number; diversity: number }
}

const navItems = ['Overview', 'Live Simulation', 'Benchmark Functions', 'Comparative Analysis', 'Statistical Results', 'Algorithm Methodology']

function download(name: string, data: string, type = 'text/csv') {
  const blob = new Blob([data], { type })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = name; a.click()
  URL.revokeObjectURL(url)
}

function App() {
  const [active, setActive] = useState('Overview')
  const [benchmarks, setBenchmarks] = useState<Record<string, Benchmark>>({})
  const [benchmark, setBenchmark] = useState('sphere')
  const [algorithm, setAlgorithm] = useState('Compare Both')
  const [population, setPopulation] = useState(30)
  const [iterations, setIterations] = useState(500)
  const [dimensions, setDimensions] = useState(2)
  const [runs, setRuns] = useState(30)
  const [seed, setSeed] = useState(42)
  const [tolerance, setTolerance] = useState(0.000001)
  const [speed, setSpeed] = useState(35)
  const [frames, setFrames] = useState<Frame[]>([])
  const [frameIndex, setFrameIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const [experiment, setExperiment] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const timer = useRef<number | null>(null)

  useEffect(() => {
    fetch('/api/benchmarks').then(r => r.json()).then(setBenchmarks).catch(() => {})
  }, [])

  useEffect(() => {
    if (playing && frameIndex < frames.length - 1) {
      timer.current = window.setTimeout(() => setFrameIndex(i => i + 1), Math.max(10, 510 - speed * 5))
    } else if (playing) setPlaying(false)
    return () => { if (timer.current) window.clearTimeout(timer.current) }
  }, [playing, frameIndex, frames, speed])

  const config = () => ({ benchmark, algorithm, population_size: population, iterations,
    dimensions, runs, seed, tolerance })

  const start = async () => {
    setLoading(true); setPlaying(false)
    try {
      const response = await fetch('/api/live', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(config()) })
      if (!response.ok) throw new Error('Live simulation request failed')
      const data = await response.json()
      setFrames(data.frames); setFrameIndex(0); setPlaying(true); setActive('Live Simulation')
    } finally { setLoading(false) }
  }

  const runExperiment = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/experiment', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(config()) })
      if (!response.ok) throw new Error('Experiment request failed')
      setExperiment(await response.json()); setActive('Comparative Analysis')
    } finally { setLoading(false) }
  }

  const runAllBenchmarks = async () => {
    setLoading(true)
    const experiments = []
    for (const name of Object.keys(benchmarks)) {
      const response = await fetch('/api/experiment', { method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ ...config(), benchmark: name, runs: Math.min(runs, 10), iterations: Math.min(iterations, 100) }) })
      if (response.ok) experiments.push(await response.json())
    }
    setExperiment({ benchmark, results: experiments[0]?.results, raw: experiments.flatMap(x => x.raw), multi: experiments })
    setActive('Comparative Analysis'); setLoading(false)
  }

  const frame = frames[frameIndex]
  const populationPlot = (data: any, color: string) => (
    <Plot data={[
      { type:'scatter3d', mode:'markers', x:data.positions.map((p:number[])=>p[0]), y:data.positions.map((p:number[])=>p[1]),
        z:data.positions.map((_p:number[],i:number)=>data.fitness[i]), marker:{size:3, color} },
      { type:'scatter3d', mode:'markers', x:[data.positions[0]?.[0] ?? 0], y:[data.positions[0]?.[1] ?? 0],
        z:[Math.min(...data.fitness)], marker:{size:7, color:'#ffffff', symbol:'diamond'} }
    ] as any} layout={{paper_bgcolor:'#101a2b',plot_bgcolor:'#101a2b',margin:{l:0,r:0,b:0,t:20},height:300,
      scene:{xaxis:{title:'x1',color:'#aab7c4',gridcolor:'#263449'},yaxis:{title:'x2',color:'#aab7c4',gridcolor:'#263449'},zaxis:{title:'fitness',color:'#aab7c4',gridcolor:'#263449'}},
      legend:{displayModeBars:false},font:{color:'#dfe8f1'},title:{text:`Iteration ${frame?.iteration ?? 0}`} }} config={{displayModeBar:false}} />
  )

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">M</span><div><strong>MFO / GOA</strong><small>Benchmark Lab</small></div></div>
        <nav>{navItems.map(item => <button key={item} className={active===item?'active':''} onClick={()=>setActive(item)}>{item}</button>)}</nav>
        <div className="status"><span></span> Backend ready</div>
      </aside>
      <main>
        <header><div><p className="eyebrow">COMPARATIVE OPTIMIZATION SYSTEM</p><h1>{active}</h1></div><div className="seed">Seed <strong>{seed}</strong></div></header>

        {active === 'Overview' && <section>
          <div className="hero-card"><p>Scientific benchmark environment</p><h2>Compare nature-inspired optimization algorithms with reproducible, real experiments.</h2>
          <button onClick={()=>setActive('Live Simulation')}>Open live simulation</button></div>
          <div className="metric-grid">
            <div><span>Benchmark functions</span><strong>{Object.keys(benchmarks).length}</strong></div>
            <div><span>Algorithms</span><strong>2</strong></div>
            <div><span>Independent runs</span><strong>{runs}</strong></div>
            <div><span>Dimensions</span><strong>{dimensions}D</strong></div>
          </div>
          <div className="card"><h3>System architecture</h3><p>React + TypeScript dashboard → FastAPI REST/WebSocket-ready API → NumPy/SciPy optimization engine → Pandas/CSV exports.</p></div>
        </section>}

        {active === 'Live Simulation' && <section>
          <div className="control-grid">
            <label>Algorithm<select value={algorithm} onChange={e=>setAlgorithm(e.target.value)}><option>MFO</option><option>GOA</option><option>Compare Both</option></select></label>
            <label>Benchmark<select value={benchmark} onChange={e=>setBenchmark(e.target.value)}>{Object.entries(benchmarks).map(([k,v])=><option key={k} value={k}>{v.name}</option>)}</select></label>
            <label>Population<input type="number" min="10" max="100" value={population} onChange={e=>setPopulation(+e.target.value)} /></label>
            <label>Iterations<input type="number" min="50" max="1000" value={iterations} onChange={e=>setIterations(+e.target.value)} /></label>
            <label>Dimensions<select value={dimensions} onChange={e=>setDimensions(+e.target.value)}>{[2,5,10,30,50].map(d=><option key={d}>{d}</option>)}</select></label>
            <label>Runs<input type="number" min="1" max="50" value={runs} onChange={e=>setRuns(+e.target.value)} /></label>
            <label>Seed<input type="number" value={seed} onChange={e=>setSeed(+e.target.value)} /></label>
            <label>Tolerance<input type="number" step="0.000001" value={tolerance} onChange={e=>setTolerance(+e.target.value)} /></label>
            <label>Speed<input type="range" min="1" max="100" value={speed} onChange={e=>setSpeed(+e.target.value)} /></label>
          </div>
          <div className="toolbar">
            <button onClick={start} disabled={loading}>{loading?'Running…':'Start'}</button>
            <button onClick={()=>setPlaying(false)}>Pause</button><button onClick={()=>setPlaying(true)}>Resume</button>
            <button onClick={()=>{setPlaying(false);setFrameIndex(0)}}>Reset</button>
            <button onClick={()=>setFrameIndex(i=>Math.min(frames.length-1,i+1))}>Step</button>
            <button onClick={runAllBenchmarks}>Run All Benchmarks</button>
          </div>
          <div className="visual-grid">
            <div className="card"><h3><span className="cyan-dot"></span>Moth-Flame Optimization</h3>{frame ? populationPlot(frame.mfo,'#55d8ff') : <div className="empty-plot">Start a simulation</div>}
              {frame && <div className="stats"><span>Best <strong>{frame.mfo.best.toExponential(3)}</strong></span><span>Mean <strong>{frame.mfo.mean.toExponential(3)}</strong></span><span>Diversity <strong>{frame.mfo.diversity.toFixed(4)}</strong></span></div>}</div>
            <div className="card"><h3><span className="orange-dot"></span>Grasshopper Optimization Algorithm</h3>{frame ? populationPlot(frame.goa,'#ff9d3d') : <div className="empty-plot">Start a simulation</div>}
              {frame && <div className="stats"><span>Best <strong>{frame.goa.best.toExponential(3)}</strong></span><span>Mean <strong>{frame.goa.mean.toExponential(3)}</strong></span><span>Diversity <strong>{frame.goa.diversity.toFixed(4)}</strong></span></div>}</div>
          </div>
          {frames.length > 0 && <div className="card"><h3>Live convergence</h3><Plot data={[
            {x:frames.map(f=>f.iteration),y:frames.map(f=>f.mfo.best),type:'scatter',mode:'lines',name:'MFO',line:{color:'#55d8ff'}},
            {x:frames.map(f=>f.iteration),y:frames.map(f=>f.goa.best),type:'scatter',mode:'lines',name:'GOA',line:{color:'#ff9d3d'}}
          ] as any} layout={{paper_bgcolor:'#101a2b',plot_bgcolor:'#101a2b',height:280,margin:{l:55,r:20,t:30,b:45},font:{color:'#dfe8f1'},yaxis:{type:'log',title:'Best objective value'}}} config={{responsive:true}} /></div>}
        </section>}

        {active === 'Benchmark Functions' && <section className="card">
          <table><thead><tr><th>Function</th><th>Category</th><th>Bounds</th><th>Global minimum</th><th>Equation</th><th>Difficulty</th></tr></thead><tbody>
          {Object.values(benchmarks).map(b=><tr key={b.name}><td>{b.name}</td><td>{b.category}</td><td>[{b.bounds[0]}, {b.bounds[1]}]</td><td>{b.optimum}</td><td>{b.equation}</td><td>{b.difficulty}</td></tr>)}
          </tbody></table>
        </section>}

        {active === 'Comparative Analysis' && <section>
          <div className="toolbar"><button onClick={runExperiment} disabled={loading}>{loading?'Running…':'Run comparison'}</button>
            <button onClick={()=>download('experiment-config.json',JSON.stringify(config(),null,2),'application/json')}>Export config</button>
            <button onClick={()=>download('experimental-results.csv', experiment ? 'algorithm,best,mean,std,runtime,success_rate,evaluations\n'+Object.entries(experiment.results||{}).map(([k,v]:any)=>[k,v.best_fitness,v.mean_fitness,v.std_fitness,v.runtime_seconds,v.success_rate,v.evaluations].join(',')).join('\n') : 'algorithm,best\n')}>Export CSV</button>
            <button onClick={()=>download('raw-results.json',JSON.stringify(experiment?.raw||[],null,2),'application/json')}>Export JSON</button>
          </div>
          {experiment ? <><div className="metric-grid">
            {Object.entries(experiment.results||{}).map(([name,r]:any)=><div key={name}><span>{name} best</span><strong>{r.best_fitness.toExponential(3)}</strong><small>Success {(r.success_rate*100).toFixed(1)}%</small></div>)}
          </div><div className="card"><h3>Actual results</h3><table><thead><tr><th>Algorithm</th><th>Best</th><th>Mean</th><th>Std. dev.</th><th>Runtime (s)</th><th>Success</th><th>Avg. eval.</th></tr></thead><tbody>
            {Object.entries(experiment.results||{}).map(([name,r]:any)=><tr key={name}><td>{name}</td><td>{r.best_fitness.toExponential(4)}</td><td>{r.mean_fitness.toExponential(4)}</td><td>{r.std_fitness.toExponential(4)}</td><td>{r.runtime_seconds.toFixed(4)}</td><td>{(r.success_rate*100).toFixed(1)}%</td><td>{r.evaluations}</td></tr>)}
          </tbody></table></div></> : <div className="card"><h3>No experiment loaded</h3><p>Run a comparison to generate actual performance metrics.</p></div>}
        </section>}

        {active === 'Statistical Results' && <section><div className="card"><h3>Statistical evaluation</h3><p>The experiment runner computes mean, median, standard deviation, confidence intervals and paired Wilcoxon tests. Run an experiment to populate matched-run statistics.</p>
          {experiment?.raw && <table><thead><tr><th>Algorithm</th><th>Run</th><th>Fitness</th><th>Evaluations</th><th>Runtime</th></tr></thead><tbody>{experiment.raw.slice(0,30).map((r:any,i:number)=><tr key={i}><td>{r.algorithm}</td><td>{r.run}</td><td>{r.fitness.toExponential(6)}</td><td>{r.evaluations}</td><td>{r.runtime_seconds.toFixed(5)}</td></tr>)}</tbody></table>}
        </div></section>}

        {active === 'Algorithm Methodology' && <section>
          <div className="method-grid">
            <div className="card"><h3>Moth-Flame Optimization</h3><p><b>Spiral:</b> S(M,F)=D exp(bt) cos(2πt)+F</p><p>MFO maintains a sorted flame archive and an adaptive flame count. Moths orbit assigned flames while reducing flame count to shift from exploration to exploitation.</p></div>
            <div className="card"><h3>Grasshopper Optimization Algorithm</h3><p><b>Social interaction:</b> s(r)=f exp(-r/l)-exp(-r)</p><p>GOA combines social attraction, repulsion and a target-guiding component. Its comfort coefficient c decreases from c<sub>max</sub> to c<sub>min</sub> across iterations.</p></div>
          </div>
          <div className="card"><h3>References</h3><p>S. Mirjalili, “Moth-Flame Optimization Algorithm: A Novel Nature-Inspired Heuristic Paradigm,” 2015.</p><p>S. Saremi, S. Mirjalili and A. Lewis, “Grasshopper Optimisation Algorithm: Theory and Application,” 2017.</p></div>
        </section>}
      </main>
    </div>
  )
}

export default App

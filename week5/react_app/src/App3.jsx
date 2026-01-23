





import { useState } from "react"

function a() {
  console.log("a runs")
  return 0
}

function App() {
  console.log("App rendered")

  const [count, setCount] = useState(() => a())

  return (
    <div style={{ padding: "20px" }}>
      <h1>Example</h1>
      <button onClick={() => setCount(count + 1)}>+</button>
      <p>{count}</p>
    </div>
  )
}

export default App

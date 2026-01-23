import { useState } from "react"

function App() {
  const [count, setCount] = useState(0)

  return (
    <div key={count} style={{ padding: "20px" }}>
      <h1>Mini React App</h1>

      <button onClick={() => setCount(count + 1)}>+</button>
      <span>{count}</span>
    </div>
  )
}

export default App

// function App() {
//   let count = 0

//   function increment() {
//     count = count + 1
//     console.log("Count:", count)
//   }

//   return (
//     <div style={{ padding: "20px" }}>
//       <h1>No useState Example</h1>
//       <button onClick={increment}>+</button>
//       <p>Count: {count}</p>
//     </div>
//   )
// }

// export default App


import { useState } from "react"

function App() {
  const [count, setCount] = useState(0)

  function increment() {
    setCount(count + 1)
  }

  return (
    <div style={{ padding: "20px" }}>
      <h1>useState Example</h1>
      <button onClick={increment}>+</button>
      <p>Count: {count}</p>
    </div>
  )
}

export default App

// import { useState } from 'react'
// import reactLogo from './assets/react.svg'
// import viteLogo from '/vite.svg'
// import './App.css'

// function App() {
//   const [count, setCount] = useState(0)

//   return (
//     <>
//       <div>
//         <a href="https://vite.dev" target="_blank">
//           <img src={viteLogo} className="logo" alt="Vite logo" />
//         </a>
//         <a href="https://react.dev" target="_blank">
//           <img src={reactLogo} className="logo react" alt="React logo" />
//         </a>
//       </div>
//       <h1>Vite + React</h1>
//       <div className="card">
//         <button onClick={() => setCount((count) => count + 1)}>
//           count is {count}
//         </button>
//         <p>
//           Edit <code>src/App.jsx</code> and save to test HMR
//         </p>
//       </div>
//       <p className="read-the-docs">
//         Click on the Vite and React logos to learn more
//       </p>
//     </>
//   )
// }

// export default App


// // import ProfileCard from "./ProfileCard"

// // function App() {
// //   return (
// //     <div style={{ padding: "20px" }}>
// //       <h1>My App</h1>

// //       <ProfileCard name="Naveen" role="Junior Data Scientist" />
// //       <ProfileCard name="Arun" role="Frontend Developer" />
// //       <ProfileCard name="Priya" role="Backend Developer" />
// //     </div>
// //   )
// // }

// // export default App


import { useState } from "react"

function runFunction() {
  console.log("run function")
  return 4
}

function App() {
  console.log("App Rendered")
  const [count, setCount] = useState(runFunction()) 
  const [text, setText] = useState("")

  function increment() {
    setCount(count + 1)
  }

  function decrement() {
    setCount(count - 1)
  }

  function handleChange(e) {
    setText(e.target.value)
  }
  const [title, setTitle] = useState("Mini React App")
  return (
    <div style={{ padding: "20px" }}>
      <h1>{title}</h1>

      <h2>Counter</h2>
      <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
        <button onClick={decrement}>-</button>
        <span>{count}</span>
        <button onClick={increment}>+</button>
      </div>

      <h2>Live Text</h2>
      <input value={text} onChange={handleChange} />
      <p>{text}</p>
    </div>
  )
}

export default App

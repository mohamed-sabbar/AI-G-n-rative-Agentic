import { useState } from 'react'
import axios from "axios";
import './App.css'

function App() {
  const [message, setMessage] = useState("")
  const [visibleImage, setVisibleImage] = useState(false)

  const handleChange = (e) => {
    const value = e.target.value
    setMessage(value)
    

  
    if (value.trim() === "") {
      setVisibleImage(false)
    } else {
      setVisibleImage(true)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try{
      localStorage.setItem("request",message)
  const res = await axios.post("http://127.0.0.1:5000/api/helloworld", {
  request: message
});
   console.log(res.data)
  }catch(error){
    console.error(error)
  }

  }

  return (
    <div className="app-container">
      <img className="logo-image" src="/logo.png" alt="Logo" />
      <p className="intro-text">
        Bienvenue dans notre application de génération graphique IA
      </p>

      <form className="form-container" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Tapez un message"
          value={message}
          onChange={handleChange}
        />
        {visibleImage && <button type="submit"><img src="/post.png"/></button>}
      </form>
    </div>
  )
}

export default App

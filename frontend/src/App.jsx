import { useState, useEffect, useRef } from 'react'
import './App.css'
import ReactMarkdown from 'react-markdown'


function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [threadId, setThreadId] = useState(() => crypto.randomUUID())

  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleNewChat = () => {
    setMessages([])
    setQuestion('')
    setThreadId(crypto.randomUUID())
  }

  const handleSend = async () => {
    if (!question.trim()) return

    const userQuestion = question

    setMessages((prev) => [
      ...prev,
      { text: userQuestion, sender: 'user' }
    ])

    setQuestion('')

    setIsLoading(true)

    try {
      const response = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          question: userQuestion,
          thread_id: threadId
        })
      })

      // // const data = await response.json()
      // const data = await response.json()

      // // Keep the typing animation visible for at least 700ms
      // await new Promise((resolve) => setTimeout(resolve, 700))
      const data = await response.json()

      const simpleMessages = [
        'hi', 'hello', 'hey',
        'good morning', 'good afternoon', 'good evening',
        'thanks', 'thank you', 'thanks a lot',
        'thank you so much'
      ]

      const normalizedQuestion = userQuestion
        .toLowerCase()
        .trim()
        .replace(/[!?.]+$/, '')

      if (simpleMessages.includes(normalizedQuestion)) {
        await new Promise((resolve) => setTimeout(resolve, 700))
      }

      setMessages((prev) => [
        ...prev,
        // { text: data.answer, sender: 'assistant' }
        {
          text: data.answer,
          sender: 'assistant',
          source: data.source
        }
      ])

    } catch (error) {
      console.error('Error:', error)
      setMessages((prev) => [
        ...prev,
        { text: 'Something went wrong. Please try again.', sender: 'assistant' }
      ])
    }
    finally {
      setIsLoading(false)
    }
  }


  return (
    <div className="app-container">

      <div className="sidebar">
        <h2>Personal AI Agent</h2>
        <button className="new-chat" onClick={handleNewChat}>
          + New Chat
        </button>
      </div>

      <div className="chat-area">

        {/* <h1>Welcome to Your Personal AI Agent</h1>
        <p>
          Ask me anything about my profile, skills, experience, and projects.
        </p> */}

        <div className="messages">
          <h1 className="welcome-message">Welcome to Your Personal AI Agent</h1>
          <p className="welcome-message">
            Ask me anything about my profile, skills, experience, and projects.
          </p>
          {messages.map((message, index) => (
            <div
              className={`message ${message.sender === 'user' ? 'user-message' : 'assistant-message'
                }`}
              key={index}
            >
              {/* {message.text} */}

              <div className="message-content">
                {message.sender === 'assistant' ? (
                  // <ReactMarkdown>{message.text}</ReactMarkdown>
                  <ReactMarkdown>
                    {message.text?.replace(/&#x20;/g, ' ').replace(/&nbsp;/g, ' ')}
                  </ReactMarkdown>
                ) : (
                  message.text
                )}
              </div>

              {/* <div>{message.text}</div>

              {message.sender === 'assistant' && message.source?.length > 0 && (
                <div className="message-sources">
                  <small>Sources: {message.source.join(', ')}</small>
                </div>
              )} */}
            </div>
          ))}

          {/* {isLoading && (
            <div className="message assistant-message">
              AI is thinking...
            </div>
          )} */}
          {isLoading && (
            <div className="message assistant-message typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input">
          <input
            type="text"
            placeholder="Ask something about my profile..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                handleSend()
              }
            }}
          />

          <button onClick={handleSend}>Send</button>
        </div>

      </div>
    </div>
  )
}

export default App

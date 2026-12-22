import { useState, useEffect, useRef } from 'react'
import './App.css'
import ReactMarkdown from 'react-markdown'


function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [threadId, setThreadId] = useState(() => crypto.randomUUID())
  const [copiedIndex, setCopiedIndex] = useState(null)

  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleCopy = async (text, index) => {
    try {
      await navigator.clipboard.writeText(text)
      setCopiedIndex(index)

      setTimeout(() => {
        setCopiedIndex(null)
      }, 1500)
    } catch (error) {
      console.error('Copy failed:', error)
    }
  }

  const handleNewChat = () => {
    setMessages([])
    setQuestion('')
    setThreadId(crypto.randomUUID())
  }

  const getAIResponse = async (userQuestion) => {
    const response = await fetch(`${import.meta.env.VITE_API_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        question: userQuestion,
        thread_id: threadId
      })
    })

    if (!response.ok) {
      throw new Error('Failed to get AI response')
    }

    return await response.json()
  }

  const handleSend = async () => {
    if (!question.trim()) return

    const userQuestion = question

    setMessages((prev) => [
      ...prev,
      // { text: userQuestion, sender: 'user' }
      {
        text: userQuestion,
        sender: 'user',
        timestamp: new Date()
      }
    ])

    setQuestion('')

    setIsLoading(true)

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          question: userQuestion,
          thread_id: threadId
        })
      })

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
        // {
        //   text: data.answer,
        //   sender: 'assistant',
        //   source: data.source
        // }
        {
          text: data.answer,
          sender: 'assistant',
          source: data.source,
          timestamp: new Date()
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

        {/* <div className="profile-section">
          <img
            src="/MyImage.jpeg"
            alt="Profile"
            className="profile-image"
          />

          <h2>Kshitij Sharma</h2>
          <p className="profile-role">GenAI Engineer</p>
        </div> */}
        <div className="profile-section">
  <img
    src="/MyImage.jpeg"
    alt="Profile"
    className="profile-image"
  />

  <div className="profile-info">
    <h2>Kshitij Sharma</h2>
    <p className="profile-role">GenAI Engineer</p>
  </div>
</div>

        <div className="sidebar-welcome">

          <div className="desktop-description">
            <h3>Hey there👋 </h3>

            <p >
               Welcome to my little corner of the digital world.
              I'm passionate about exploring new technologies and
              turning creative ideas into meaningful solutions.
              Always learning, building, and growing along the way!
            </p>
          </div>

          <p className="mobile-description">
            Hey there, explore my world!
          </p>
        </div>

        <div className="sidebar-bottom">
          <button className="clear-chat" onClick={handleNewChat}>
            🗑 Clear Chat
          </button>
        </div>

      </div>

      {/* <div className="sidebar">
        <h2>Personal AI Agent</h2>
        <button className="new-chat" onClick={handleNewChat}>
          + New Chat
        </button>
      </div> */}

      <div className="chat-area">

        <div className="messages">
          <h1 className="welcome-message">Welcome to Personal AI Agent</h1>
          <p className="welcome-message">
            Ask anything about my profile, skills, experience, and projects.
          </p>
          {/* <div className="ai-orb-container">
            <div
              className="ai-orb"
              onMouseMove={(e) => {
                const rect = e.currentTarget.getBoundingClientRect()
                const x = (e.clientX - rect.left) / rect.width
                const y = (e.clientY - rect.top) / rect.height

                e.currentTarget.style.setProperty('--rotateX', `${(0.5 - y) * 25}deg`)
                e.currentTarget.style.setProperty('--rotateY', `${(x - 0.5) * 25}deg`)
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.setProperty('--rotateX', '0deg')
                e.currentTarget.style.setProperty('--rotateY', '0deg')
              }}
            >
              <div className="orb-core"></div>
              <div className="orb-ring ring-one"></div>
              <div className="orb-ring ring-two"></div>
              <div className="orb-glow"></div>
            </div>
            <span className="orb-label">AI PROFILE ASSISTANT</span>
          </div> */}
          <div className="ai-orb-container">
            <div className="orb-float">
              <div
                className="ai-orb"
                onMouseMove={(e) => {
                  const rect = e.currentTarget.getBoundingClientRect()
                  const x = (e.clientX - rect.left) / rect.width
                  const y = (e.clientY - rect.top) / rect.height

                  e.currentTarget.style.setProperty('--rotateX', `${(0.5 - y) * 25}deg`)
                  e.currentTarget.style.setProperty('--rotateY', `${(x - 0.5) * 25}deg`)
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.setProperty('--rotateX', '0deg')
                  e.currentTarget.style.setProperty('--rotateY', '0deg')
                }}
              >
                <div className="orb-core"></div>
                <div className="orb-ring ring-one"></div>
                <div className="orb-ring ring-two"></div>
                <div className="orb-glow"></div>
              </div>
            </div>

            <span className="orb-label">AI PROFILE ASSISTANT</span>
          </div>
          {messages.map((message, index) => (
            <div
              className={`message ${message.sender === 'user' ? 'user-message' : 'assistant-message'
                }`}
              key={index}
            >
              <div className="message-content">
                {message.sender === 'assistant' ? (
                  <>
                    <ReactMarkdown>
                      {message.text?.replace(/&#x20;/g, ' ').replace(/&nbsp;/g, ' ')}
                    </ReactMarkdown>

                    <button
                      className="copy-button"
                      onClick={() => handleCopy(message.text, index)}
                      title="Copy response"
                    >
                      {copiedIndex === index ? '✓ Copied' : '📋 Copy'}
                    </button>
                  </>
                ) : (
                  message.text
                )}
              </div>
              {message.timestamp && (
                <div className="message-timestamp">
                  {new Date(message.timestamp).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              )}

              {/* <div className="message-content">
                {message.sender === 'assistant' ? (
                  <ReactMarkdown>
                    {message.text?.replace(/&#x20;/g, ' ').replace(/&nbsp;/g, ' ')}
                  </ReactMarkdown>
                ) : (
                  message.text
                )}
              </div> */}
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

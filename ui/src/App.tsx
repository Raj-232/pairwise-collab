import { FormEvent, useEffect, useMemo, useRef, useState } from 'react'

import {
  resetEditor,
  setCode,
  setError,
  setRoomId,
  setStatus,
  setSuggestion,
} from './store/editorSlice'
import { useAppDispatch, useAppSelector } from './store/hooks'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1'
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL ?? 'ws://localhost:8000/ws'

type ServerMessage = {
  type: 'sync' | 'update'
  code: string
  cursorPosition?: number
}

function App() {
  const dispatch = useAppDispatch()
  const { roomId, code, suggestion, status, errorMessage } = useAppSelector(
    (state) => state.editor,
  )
  const [joiningRoomId, setJoiningRoomId] = useState('')
  const [isCreatingRoom, setIsCreatingRoom] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const autocompleteTimer = useRef<number | null>(null)

  const shareLink = useMemo(
    () => (roomId ? `${window.location.origin}?room=${roomId}` : ''),
    [roomId],
  )

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const requestedRoom = params.get('room')
    if (requestedRoom) {
      dispatch(setRoomId(requestedRoom))
      setJoiningRoomId(requestedRoom)
    }
  }, [dispatch])

  useEffect(() => {
    if (!roomId) return

    // Close existing connection if any
    if (wsRef.current) {
      wsRef.current.close()
    }

    dispatch(setStatus('connecting'))
    
    try {
      const ws = new WebSocket(`${WS_BASE_URL}/${roomId}`)
      wsRef.current = ws

      ws.onopen = () => {
        console.log('WebSocket connected for room:', roomId)
        dispatch(setStatus('connected'))
        dispatch(setError(null))
      }

      ws.onmessage = (event) => {
        try {
          console.log('Received WebSocket message:', event.data)
          const payload: ServerMessage = JSON.parse(event.data)
          
          if (payload.type === 'sync' || payload.type === 'update') {
            // Only update if the code is different to avoid unnecessary re-renders
            if (payload.code !== code) {
              dispatch(setCode(payload.code))
            }
          }
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
          dispatch(setError('Failed to parse live update.'))
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        dispatch(setError('WebSocket connection failed.'))
        dispatch(setStatus('error'))
      }

      ws.onclose = (event) => {
        console.log('WebSocket closed:', event.code, event.reason)
        wsRef.current = null
        if (event.code !== 1000) { // Normal closure
          dispatch(setStatus('disconnected'))
          if (event.code === 1006) {
            dispatch(setError('Unable to connect to room. It may not exist.'))
          }
        } else {
          dispatch(setStatus('idle'))
        }
      }
    } catch (error) {
      console.error('WebSocket creation failed:', error)
      dispatch(setError('Failed to create WebSocket connection.'))
      dispatch(setStatus('error'))
    }

    return () => {
      if (wsRef.current) {
        wsRef.current.close(1000, 'Component unmounting')
      }
    }
  }, [dispatch, roomId])

  useEffect(() => {
    if (!roomId || !code.trim()) {
      dispatch(setSuggestion(''))
      return
    }

    if (autocompleteTimer.current) {
      window.clearTimeout(autocompleteTimer.current)
    }

    autocompleteTimer.current = window.setTimeout(async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/autocomplete`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            code,
            cursorPosition: code.length,
            language: 'python',
          }),
        })
        
        if (!response.ok) {
          throw new Error(`Autocomplete failed: ${response.status}`)
        }
        
        const data = await response.json()
        dispatch(setSuggestion(data.suggestion ?? ''))
      } catch (error) {
        console.error('Autocomplete error:', error)
        dispatch(setSuggestion(''))
      }
    }, 600)

    return () => {
      if (autocompleteTimer.current) {
        window.clearTimeout(autocompleteTimer.current)
      }
    }
  }, [code, dispatch, roomId])

  const handleCreateRoom = async () => {
    setIsCreatingRoom(true)
    dispatch(setError(null))
    try {
      const response = await fetch(`${API_BASE_URL}/rooms`, {
        method: 'POST',
      })
      
      if (!response.ok) {
        throw new Error(`Unable to create room: ${response.status}`)
      }
      
      const data = await response.json()
      dispatch(setRoomId(data.roomId))
      setJoiningRoomId(data.roomId)
      
      // Update URL without page reload
      const url = new URL(window.location.href)
      url.searchParams.set('room', data.roomId)
      window.history.pushState({}, '', url.toString())
    } catch (error) {
      console.error('Create room error:', error)
      dispatch(setError('Unable to create room right now.'))
    } finally {
      setIsCreatingRoom(false)
    }
  }

  const handleJoinRoom = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!joiningRoomId.trim()) {
      return
    }
    dispatch(setRoomId(joiningRoomId.trim()))
    
    // Update URL without page reload
    const url = new URL(window.location.href)
    url.searchParams.set('room', joiningRoomId.trim())
    window.history.pushState({}, '', url.toString())
  }

  const handleCodeChange = (event: React.ChangeEvent<HTMLTextAreaElement>) => {
    const nextValue = event.target.value
    const cursorPosition = event.target.selectionStart
    
    dispatch(setCode(nextValue))

    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      const payload = {
        type: 'update',
        code: nextValue,
        cursorPosition,
      }
      console.log('Sending WebSocket message:', payload)
      wsRef.current.send(JSON.stringify(payload))
    }
  }

  const handleCopyLink = async () => {
    if (!shareLink) return
    try {
      await navigator.clipboard.writeText(shareLink)
      // You could add a toast notification here
    } catch (error) {
      console.error('Failed to copy link:', error)
    }
  }

  const handleLeaveRoom = () => {
    if (wsRef.current) {
      wsRef.current.close(1000, 'User left room')
    }
    
    // Clear URL parameter
    const url = new URL(window.location.href)
    url.searchParams.delete('room')
    window.history.pushState({}, '', url.toString())
    
    dispatch(resetEditor())
    setJoiningRoomId('')
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">Prototype</p>
          <h1>Pair Programming Room</h1>
        </div>
        <span className={`status-badge status-${status}`}>
          {status === 'connected' ? 'connected' : status}
        </span>
      </header>

      <section className="panel">
        <div className="panel-row">
          <button onClick={handleCreateRoom} disabled={isCreatingRoom}>
            {isCreatingRoom ? 'Creating…' : 'Create a room'}
          </button>
          <form className="join-form" onSubmit={handleJoinRoom}>
            <input
              type="text"
              placeholder="Room ID"
              value={joiningRoomId}
              onChange={(event) => setJoiningRoomId(event.target.value)}
            />
            <button type="submit" disabled={!joiningRoomId.trim()}>
              Join
            </button>
          </form>
        </div>
        {roomId && (
          <div className="room-meta">
            <p>
              Room <strong>{roomId}</strong>
            </p>
            <div className="room-actions">
              <button onClick={handleCopyLink}>Copy invite link</button>
              <button onClick={handleLeaveRoom} className="ghost">
                Leave room
              </button>
            </div>
          </div>
        )}
        {errorMessage && <p className="error-text">{errorMessage}</p>}
      </section>

      <section className="editor-section">
        <textarea
          className="editor"
          placeholder="Start typing Python code..."
          value={code}
          onChange={handleCodeChange}
          disabled={!roomId || status !== 'connected'}
        />
        <aside className="suggestion-card">
          <div className="suggestion-header">
            <h2>AI Suggestion</h2>
            <span>{suggestion ? 'Live' : 'Waiting…'}</span>
          </div>
          <pre className="suggestion-body">
            {suggestion || 'Pause typing for ~600ms to fetch a suggestion.'}
          </pre>
        </aside>
      </section>
    </div>
  )
}

export default App
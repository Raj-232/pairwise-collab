import { PayloadAction, createSlice } from '@reduxjs/toolkit'

export type ConnectionStatus = 'idle' | 'connecting' | 'connected' | 'error' | 'disconnected'

export interface EditorState {
  roomId: string
  code: string
  suggestion: string
  status: ConnectionStatus
  errorMessage: string | null
}

const initialState: EditorState = {
  roomId: '',
  code: '',
  suggestion: '',
  status: 'idle',
  errorMessage: null,
}

const editorSlice = createSlice({
  name: 'editor',
  initialState,
  reducers: {
    setRoomId(state, action: PayloadAction<string>) {
      state.roomId = action.payload
    },
    setCode(state, action: PayloadAction<string>) {
      state.code = action.payload
    },
    setSuggestion(state, action: PayloadAction<string>) {
      state.suggestion = action.payload
    },
    setStatus(state, action: PayloadAction<ConnectionStatus>) {
      state.status = action.payload
      if (action.payload !== 'error') {
        state.errorMessage = null
      }
    },
    setError(state, action: PayloadAction<string | null>) {
      state.errorMessage = action.payload
      state.status = action.payload ? 'error' : state.status
    },
    resetEditor() {
      return initialState
    },
  },
})

export const { setRoomId, setCode, setSuggestion, setStatus, setError, resetEditor } =
  editorSlice.actions

export default editorSlice.reducer



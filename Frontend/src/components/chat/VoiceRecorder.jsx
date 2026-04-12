import React, { useState, useRef, useCallback } from 'react'
import { Mic, Square, Loader2 } from 'lucide-react'

const VoiceRecorder = ({ onTranscript, language = 'en' }) => {
  const [isRecording, setIsRecording] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const mediaRecorder = useRef(null)
  const audioChunks = useRef([])

  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      mediaRecorder.current = new MediaRecorder(stream)
      audioChunks.current = []

      mediaRecorder.current.ondataavailable = (event) => {
        audioChunks.current.push(event.data)
      }

      mediaRecorder.current.onstop = async () => {
        const audioBlob = new Blob(audioChunks.current, { type: 'audio/webm' })
        stream.getTracks().forEach(track => track.stop())
        
        setIsProcessing(true)
        try {
          // Send to backend for transcription
          const formData = new FormData()
          formData.append('audio', audioBlob)
          formData.append('language', language)
          
          const response = await fetch('/api/v1/chat/transcribe', {
            method: 'POST',
            body: formData,
          })
          const data = await response.json()
          
          if (data.success && data.transcript) {
            onTranscript?.(data.transcript)
          }
        } catch (error) {
          console.error('Transcription error:', error)
        } finally {
          setIsProcessing(false)
        }
      }

      mediaRecorder.current.start()
      setIsRecording(true)
    } catch (error) {
      console.error('Error starting recording:', error)
    }
  }, [language, onTranscript])

  const stopRecording = useCallback(() => {
    if (mediaRecorder.current && isRecording) {
      mediaRecorder.current.stop()
      setIsRecording(false)
    }
  }, [isRecording])

  return (
    <div className="flex items-center justify-center">
      <button
        onClick={isRecording ? stopRecording : startRecording}
        disabled={isProcessing}
        className={`p-4 rounded-full transition-all ${
          isRecording
            ? 'bg-red-500 hover:bg-red-600 animate-pulse'
            : 'bg-primary-600 hover:bg-primary-700'
        } text-white disabled:opacity-50`}
      >
        {isProcessing ? (
          <Loader2 className="h-6 w-6 animate-spin" />
        ) : isRecording ? (
          <Square className="h-6 w-6" />
        ) : (
          <Mic className="h-6 w-6" />
        )}
      </button>
      {isRecording && (
        <span className="ml-3 text-sm text-red-500 animate-pulse">Recording...</span>
      )}
    </div>
  )
}

export default VoiceRecorder
// app/page.tsx

"use client"

import { useState } from "react"
import Header from "@/components/header"
import LandingPage from "@/components/landing-page"
import ChatInterface from "@/components/chat-interface"

export default function Home() {
  const [policyUploaded, setPolicyUploaded] = useState(false)
  const [fileName, setFileName] = useState("")

  const handlePolicyUpload = (name: string) => {
    setFileName(name)
    setPolicyUploaded(true)
  }

  const handleClearChat = () => {
    setPolicyUploaded(false)
    setFileName("")
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />
      {!policyUploaded ? (
        <LandingPage onUpload={handlePolicyUpload} />
      ) : (
        <ChatInterface fileName={fileName} onClearChat={handleClearChat} />
      )}
    </div>
  )
}

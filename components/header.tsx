"use client"

import { Shield } from "lucide-react"

export default function Header() {
  return (
    <header className="border-b border-border bg-card">
      <div className="mx-auto max-w-6xl px-4 py-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-primary p-2">
            <Shield className="h-6 w-6 text-primary-foreground" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground">Medical Insurance Policy Chatbot</h1>
            <p className="text-sm text-muted-foreground">
              Ask questions about your coverage, claims, and policy details
            </p>
          </div>
        </div>
      </div>
    </header>
  )
}

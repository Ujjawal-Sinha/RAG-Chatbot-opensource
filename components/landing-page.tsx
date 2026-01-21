"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import PDFUploader from "./pdf-uploader"
import { FileText } from "lucide-react"

interface LandingPageProps {
  onUpload: (fileName: string) => void
}

export default function LandingPage({ onUpload }: LandingPageProps) {
  const [showUploader, setShowUploader] = useState(false)

  return (
    <main className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="text-center">
        <div className="mb-6 flex justify-center">
          <div className="rounded-2xl bg-primary/10 p-6">
            <FileText className="h-16 w-16 text-primary" />
          </div>
        </div>
        <h2 className="mb-4 text-4xl font-bold text-foreground">Upload Your Insurance Policy</h2>
        <p className="mb-8 text-xl text-muted-foreground">
          Upload your medical insurance policy PDF and ask any questions about coverage, exclusions, claims, waiting
          periods, and more. Get instant, accurate answers directly from your policy document.
        </p>

        {!showUploader ? (
          <Button onClick={() => setShowUploader(true)} size="lg" className="mb-12 px-8 py-6 text-lg">
            Upload Policy PDF
          </Button>
        ) : (
          <div className="mb-12">
            <PDFUploader onUpload={onUpload} />
          </div>
        )}

        <div className="grid gap-6 md:grid-cols-3">
          <Card className="p-6 text-left">
            <div className="mb-4 inline-flex rounded-lg bg-primary/10 p-3">
              <span className="text-2xl font-bold text-primary">1</span>
            </div>
            <h3 className="mb-2 font-semibold text-foreground">Upload PDF</h3>
            <p className="text-sm text-muted-foreground">Upload your medical insurance policy document in PDF format</p>
          </Card>
          <Card className="p-6 text-left">
            <div className="mb-4 inline-flex rounded-lg bg-primary/10 p-3">
              <span className="text-2xl font-bold text-primary">2</span>
            </div>
            <h3 className="mb-2 font-semibold text-foreground">Ask Questions</h3>
            <p className="text-sm text-muted-foreground">
              Ask any questions about coverage, claims, waiting periods, and more
            </p>
          </Card>
          <Card className="p-6 text-left">
            <div className="mb-4 inline-flex rounded-lg bg-primary/10 p-3">
              <span className="text-2xl font-bold text-primary">3</span>
            </div>
            <h3 className="mb-2 font-semibold text-foreground">Get Answers</h3>
            <p className="text-sm text-muted-foreground">
              Receive accurate answers sourced directly from your policy document
            </p>
          </Card>
        </div>
      </div>
    </main>
  )
}

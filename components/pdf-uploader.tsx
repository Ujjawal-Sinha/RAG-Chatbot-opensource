"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Upload, Loader2, CheckCircle, AlertCircle } from "lucide-react"

interface PDFUploaderProps {
  onUpload: (fileName: string) => void
}

export default function PDFUploader({ onUpload }: PDFUploaderProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState<"idle" | "success" | "error">("idle")
  const [fileName, setFileName] = useState("")
  const [errorMessage, setErrorMessage] = useState("")

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const processFile = async (file: File) => {
    if (!file.name.endsWith(".pdf")) {
      setErrorMessage("Please upload a PDF file")
      setUploadStatus("error")
      return
    }

    setIsUploading(true)
    setUploadStatus("idle")
    setErrorMessage("")

    try {
      const formData = new FormData()
      formData.append("file", file)

      const response = await fetch("/api/upload", {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        throw new Error("Upload failed")
      }

      setFileName(file.name)
      setUploadStatus("success")
      setTimeout(() => {
        onUpload(file.name)
      }, 1500)
    } catch (error) {
      setErrorMessage("Failed to upload and process the PDF")
      setUploadStatus("error")
    } finally {
      setIsUploading(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const files = e.dataTransfer.files
    if (files.length > 0) {
      processFile(files[0])
    }
  }

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.currentTarget.files
    if (files && files.length > 0) {
      processFile(files[0])
    }
  }

  return (
    <Card className="p-8">
      <div className="space-y-6">
        {uploadStatus === "idle" && (
          <>
            <label
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-8 transition-colors ${
                isDragging ? "border-primary bg-primary/5" : "border-border hover:border-primary/50"
              }`}
            >
              <Upload className="mb-4 h-12 w-12 text-primary" />
              <span className="mb-2 text-lg font-semibold text-foreground">Drag and drop your PDF here</span>
              <span className="text-sm text-muted-foreground">or click to browse</span>
              <input type="file" accept=".pdf" onChange={handleFileInput} className="hidden" />
            </label>

            <div className="space-y-3">
              <p className="text-center text-sm text-muted-foreground">
                We support PDF files up to 50MB. Your document is processed locally and not stored on our servers.
              </p>
            </div>
          </>
        )}

        {isUploading && (
          <div className="flex flex-col items-center justify-center space-y-4 py-8">
            <Loader2 className="h-8 w-8 animate-spin text-primary" />
            <div className="text-center">
              <p className="font-semibold text-foreground">Processing PDF</p>
              <p className="text-sm text-muted-foreground">Extracting text and generating embeddings...</p>
            </div>
          </div>
        )}

        {uploadStatus === "success" && (
          <div className="flex flex-col items-center justify-center space-y-4 py-8">
            <CheckCircle className="h-12 w-12 text-green-600" />
            <div className="text-center">
              <p className="font-semibold text-foreground">Policy Indexed Successfully</p>
              <p className="text-sm text-muted-foreground">{fileName}</p>
            </div>
          </div>
        )}

        {uploadStatus === "error" && (
          <div className="flex flex-col items-center justify-center space-y-4 py-8">
            <AlertCircle className="h-12 w-12 text-destructive" />
            <div className="text-center">
              <p className="font-semibold text-foreground">Upload Failed</p>
              <p className="text-sm text-muted-foreground">{errorMessage}</p>
              <Button
                onClick={() => {
                  setUploadStatus("idle")
                  setErrorMessage("")
                }}
                variant="outline"
                className="mt-4"
              >
                Try Again
              </Button>
            </div>
          </div>
        )}
      </div>
    </Card>
  )
}

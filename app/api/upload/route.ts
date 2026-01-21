// app/api/upload/route.ts

import { type NextRequest, NextResponse } from "next/server"

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000"

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const file = formData.get("file") as File

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 })
    }

    if (!file.name.endsWith(".pdf")) {
      return NextResponse.json({ error: "Only PDF files are supported" }, { status: 400 })
    }

    const backendFormData = new FormData()
    const arrayBuffer = await file.arrayBuffer()
    const blob = new Blob([arrayBuffer], { type: "application/pdf" })
    backendFormData.append("file", blob, file.name)

    console.log("Uploading file to backend:", `${BACKEND_URL}/api/upload`)

    const response = await fetch(`${BACKEND_URL}/api/upload`, {
      method: "POST",
      body: backendFormData as any,
    })

    if (!response.ok) {
      const errorData = await response.json()
      console.error("Backend upload error:", errorData)
      return NextResponse.json({ error: errorData.detail || "Upload failed" }, { status: response.status })
    }

    const data = await response.json()
    console.log("Upload successful:", data)

    return NextResponse.json({
      filename: file.name,
      status: "success",
      chunks: data.chunks,
    })
  } catch (error) {
    console.error("Upload error:", error)
    return NextResponse.json({ error: "Upload failed" }, { status: 500 })
  }
}

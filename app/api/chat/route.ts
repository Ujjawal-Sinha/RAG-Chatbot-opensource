// app/api/chat/route.ts

import { type NextRequest, NextResponse } from "next/server"

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000"

// Mock RAG response generation
function generateMockAnswer(question: string): string {
  // In production, this would call the Gemini API with retrieved context
  const answers: Record<string, string> = {
    coverage:
      "Based on your policy, hospitalization expenses are covered after the waiting period of 30 days from the date of enrollment. Room and board charges are covered up to 50% for General wards and 100% for Semi-private rooms.",
    exclusion:
      "Common exclusions in medical insurance policies typically include pre-existing conditions (for the first 12 months), cosmetic procedures, fertility treatments, and alternative medicine treatments unless specifically mentioned in your policy.",
    claim:
      "To file a claim, you need to submit the claim form within 90 days of discharge, along with original medical bills, prescription copies, and discharge summary to your insurance company's claim department.",
    waiting:
      "The waiting period for general illnesses is 30 days from the date of policy issuance. For pre-existing conditions, there's typically a waiting period of 12-24 months, depending on your policy terms.",
    deductible:
      "Your policy has a deductible of ₹10,000 per claim year. This means you'll need to pay the first ₹10,000 of eligible medical expenses out of pocket, after which the insurance coverage begins.",
  }

  const lowerQuestion = question.toLowerCase()
  for (const [key, answer] of Object.entries(answers)) {
    if (lowerQuestion.includes(key)) {
      return answer
    }
  }

  return "This question is not answered in the policy document. Please refer to your policy documents or contact your insurance provider for specific details about your coverage."
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { question } = body

    if (!question) {
      return NextResponse.json({ error: "Question is required" }, { status: 400 })
    }

    console.log("Sending question to backend:", question)

    const response = await fetch(`${BACKEND_URL}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question }),
    })


    if (!response.ok) {
      const errorData = await response.json()
      console.error("Backend chat error:", errorData)
      return NextResponse.json({ error: errorData.detail || "Failed to process question" }, { status: response.status })
    }

    const data = await response.json()
    console.log("Chat response received:", data)

    return NextResponse.json(data)
  } catch (error) {
    console.error("Chat error:", error)
    return NextResponse.json({ error: "Failed to process question" }, { status: 500 })
  }
}

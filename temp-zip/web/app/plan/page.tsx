// path: ./web/app/plan/page.tsx
'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { Alert, AlertDescription } from '@/components/ui/alert'
import TranscriptTable from '@/components/TranscriptTable'
import MappedTable from '@/components/MappedTable'
import UnmetList from '@/components/UnmetList'
import Callouts from '@/components/Callouts'
import NextTermCards from '@/components/NextTermCards'
import Loader from '@/components/Loader'
import { ArrowLeft, ArrowRight, Upload } from 'lucide-react'
import Link from 'next/link'

interface ParsedCourse {
  code: string
  title?: string
  credits?: number
  grade?: string
  confidence: number
}

interface Program {
  key: string
  name: string
  gpa_min?: number
}

interface MappedCourse {
  source: {
    code: string
    title?: string
    credits?: number
    grade?: string
  }
  target?: {
    code: string
    title: string
    credits: number
  }
  status: 'equivalent' | 'bucketed' | 'no_match'
  min_grade_ok: boolean
  citation_url?: string
}

interface UnmetRequirement {
  type: 'exact' | 'bucket' | 'credit_total'
  detail: any
}

interface SuggestedCourse {
  source_course_code: string
  title: string
  credits: number
  reason: string
}

interface PlanResult {
  mapped: MappedCourse[]
  unmet: UnmetRequirement[]
  gpa_rule: {
    required?: number
    user_estimate?: number
    ok?: boolean
  }
  residency_rule: {
    min_at_target: number
    est_remaining: number
  }
  suggested_next_term: SuggestedCourse[]
  confidence: number
}

const SCHOOLS = [
  { key: 'FSC', name: 'Farmingdale State College' },
  { key: 'SBU', name: 'Stony Brook University' },
  { key: 'BING', name: 'Binghamton University' },
  { key: 'UB', name: 'University at Buffalo' },
  { key: 'UAlbany', name: 'University at Albany' },
  { key: 'GEN', name: 'SUNY Geneseo' }
]

export default function PlanPage() {
  const [step, setStep] = useState(1)
  const [transcriptText, setTranscriptText] = useState('')
  const [parsedCourses, setParsedCourses] = useState<ParsedCourse[]>([])
  const [lowConfidence, setLowConfidence] = useState<number[]>([])
  const [transcriptId, setTranscriptId] = useState('')
  const [sourceSchool, setSourceSchool] = useState('')
  const [targetSchool, setTargetSchool] = useState('')
  const [program, setProgram] = useState('')
  const [programs, setPrograms] = useState<Program[]>([])
  const [planResult, setPlanResult] = useState<PlanResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const parseTranscript = async () => {
    if (!transcriptText.trim()) {
      setError('Please enter your transcript text')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/transcripts/parse`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ transcript_text: transcriptText }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error?.message || 'Failed to parse transcript')
      }

      const data = await response.json()
      setParsedCourses(data.courses)
      setLowConfidence(data.low_confidence)
      setTranscriptId(data.transcript_id)
      setStep(2)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to parse transcript')
    } finally {
      setLoading(false)
    }
  }

  const loadPrograms = async (schoolKey: string) => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/programs?school=${schoolKey}`)
      if (response.ok) {
        const data = await response.json()
        setPrograms(data)
      }
    } catch (err) {
      console.error('Failed to load programs:', err)
    }
  }

  const generatePlan = async () => {
    if (!transcriptId || !sourceSchool || !targetSchool) {
      setError('Please complete all required fields')
      return
    }

    setLoading(true)
    setError('')

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/plan`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          transcript_id: transcriptId,
          source_school: sourceSchool,
          target_school: targetSchool,
          program: program || undefined,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error?.message || 'Failed to generate plan')
      }

      const data = await response.json()
      setPlanResult(data)
      setStep(3)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate plan')
    } finally {
      setLoading(false)
    }
  }

  const handleTargetSchoolChange = (value: string) => {
    setTargetSchool(value)
    setProgram('')
    if (value) {
      loadPrograms(value)
    } else {
      setPrograms([])
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <Link href="/" className="inline-flex items-center text-blue-600 hover:text-blue-800 mb-4">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Home
          </Link>
          <h1 className="text-3xl font-bold text-gray-900">Transfer Planning Wizard</h1>
          <p className="text-gray-600 mt-2">Plan your transfer between SUNY schools</p>
        </div>

        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-center space-x-4">
            {[1, 2, 3].map((stepNum) => (
              <div key={stepNum} className="flex items-center">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                  step >= stepNum ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-600'
                }`}>
                  {stepNum}
                </div>
                {stepNum < 3 && (
                  <div className={`w-16 h-1 mx-2 ${
                    step > stepNum ? 'bg-blue-600' : 'bg-gray-200'
                  }`} />
                )}
              </div>
            ))}
          </div>
          <div className="flex justify-center mt-4 space-x-16">
            <span className={`text-sm ${step >= 1 ? 'text-blue-600 font-medium' : 'text-gray-500'}`}>
              Parse Transcript
            </span>
            <span className={`text-sm ${step >= 2 ? 'text-blue-600 font-medium' : 'text-gray-500'}`}>
              Select Schools
            </span>
            <span className={`text-sm ${step >= 3 ? 'text-blue-600 font-medium' : 'text-gray-500'}`}>
              View Results
            </span>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <Alert className="mb-6 border-red-200 bg-red-50">
            <AlertDescription className="text-red-800">{error}</AlertDescription>
          </Alert>
        )}

        {/* Step 1: Parse Transcript */}
        {step === 1 && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Upload className="h-5 w-5 mr-2" />
                Step 1: Upload Your Transcript
              </CardTitle>
              <CardDescription>
                Paste your transcript text below. We'll automatically extract your courses.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="transcript">Transcript Text</Label>
                <Textarea
                  id="transcript"
                  placeholder="Paste your transcript text here..."
                  value={transcriptText}
                  onChange={(e) => setTranscriptText(e.target.value)}
                  className="min-h-[300px] mt-2"
                />
              </div>
              <Button onClick={parseTranscript} disabled={loading} className="w-full">
                {loading ? <Loader /> : 'Parse Transcript'}
              </Button>
            </CardContent>
          </Card>
        )}

        {/* Step 2: Select Schools */}
        {step === 2 && (
          <Card>
            <CardHeader>
              <CardTitle>Step 2: Select Your Schools</CardTitle>
              <CardDescription>
                Choose your current school and target school for transfer.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Review Parsed Courses */}
              <div>
                <h3 className="text-lg font-semibold mb-4">Parsed Courses ({parsedCourses.length})</h3>
                <TranscriptTable 
                  courses={parsedCourses} 
                  lowConfidence={lowConfidence}
                  onEdit={(index, course) => {
                    const updated = [...parsedCourses]
                    updated[index] = course
                    setParsedCourses(updated)
                  }}
                />
              </div>

              {/* School Selection */}
              <div className="grid md:grid-cols-2 gap-6">
                <div>
                  <Label htmlFor="source-school">Current School</Label>
                  <Select value={sourceSchool} onValueChange={setSourceSchool}>
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder="Select your current school" />
                    </SelectTrigger>
                    <SelectContent>
                      {SCHOOLS.map((school) => (
                        <SelectItem key={school.key} value={school.key}>
                          {school.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label htmlFor="target-school">Target School</Label>
                  <Select value={targetSchool} onValueChange={handleTargetSchoolChange}>
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder="Select your target school" />
                    </SelectTrigger>
                    <SelectContent>
                      {SCHOOLS.map((school) => (
                        <SelectItem key={school.key} value={school.key}>
                          {school.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              {/* Program Selection */}
              {programs.length > 0 && (
                <div>
                  <Label htmlFor="program">Program (Optional)</Label>
                  <Select value={program} onValueChange={setProgram}>
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder="Select a program" />
                    </SelectTrigger>
                    <SelectContent>
                      {programs.map((prog) => (
                        <SelectItem key={prog.key} value={prog.key}>
                          {prog.name}
                          {prog.gpa_min && ` (GPA: ${prog.gpa_min}+)`}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              )}

              <div className="flex space-x-4">
                <Button variant="outline" onClick={() => setStep(1)}>
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back
                </Button>
                <Button onClick={generatePlan} disabled={loading} className="flex-1">
                  {loading ? <Loader /> : 'Generate Transfer Plan'}
                  <ArrowRight className="h-4 w-4 ml-2" />
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Step 3: Results */}
        {step === 3 && planResult && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Transfer Plan Results</CardTitle>
                <CardDescription>
                  Here's your personalized transfer plan with course mappings and recommendations.
                </CardDescription>
              </CardHeader>
            </Card>

            <Tabs defaultValue="mapped" className="w-full">
              <TabsList className="grid w-full grid-cols-4">
                <TabsTrigger value="mapped">Course Mappings</TabsTrigger>
                <TabsTrigger value="unmet">Unmet Requirements</TabsTrigger>
                <TabsTrigger value="rules">Rules & GPA</TabsTrigger>
                <TabsTrigger value="next">Next Term Plan</TabsTrigger>
              </TabsList>

              <TabsContent value="mapped" className="space-y-4">
                <MappedTable mappedCourses={planResult.mapped} />
              </TabsContent>

              <TabsContent value="unmet" className="space-y-4">
                <UnmetList unmetRequirements={planResult.unmet} />
              </TabsContent>

              <TabsContent value="rules" className="space-y-4">
                <Callouts 
                  gpaRule={planResult.gpa_rule}
                  residencyRule={planResult.residency_rule}
                />
              </TabsContent>

              <TabsContent value="next" className="space-y-4">
                <NextTermCards suggestedCourses={planResult.suggested_next_term} />
              </TabsContent>
            </Tabs>

            <div className="flex justify-center">
              <Button onClick={() => {
                setStep(1)
                setTranscriptText('')
                setParsedCourses([])
                setPlanResult(null)
                setSourceSchool('')
                setTargetSchool('')
                setProgram('')
              }}>
                Start New Plan
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}



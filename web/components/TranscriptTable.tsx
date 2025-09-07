// path: ./web/components/TranscriptTable.tsx
'use client'

import { useState } from 'react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Edit, Check, X, AlertTriangle } from 'lucide-react'

interface ParsedCourse {
  code: string
  title?: string
  credits?: number
  grade?: string
  confidence: number
}

interface TranscriptTableProps {
  courses: ParsedCourse[]
  lowConfidence: number[]
  onEdit: (index: number, course: ParsedCourse) => void
}

export default function TranscriptTable({ courses, lowConfidence, onEdit }: TranscriptTableProps) {
  const [editingIndex, setEditingIndex] = useState<number | null>(null)
  const [editData, setEditData] = useState<ParsedCourse | null>(null)

  const startEdit = (index: number) => {
    setEditingIndex(index)
    setEditData({ ...courses[index] })
  }

  const saveEdit = () => {
    if (editingIndex !== null && editData) {
      onEdit(editingIndex, editData)
      setEditingIndex(null)
      setEditData(null)
    }
  }

  const cancelEdit = () => {
    setEditingIndex(null)
    setEditData(null)
  }

  const getConfidenceBadge = (confidence: number, index: number) => {
    if (lowConfidence.includes(index)) {
      return <Badge variant="warning" className="flex items-center gap-1">
        <AlertTriangle className="h-3 w-3" />
        Low Confidence
      </Badge>
    }
    if (confidence >= 0.9) {
      return <Badge variant="success">High Confidence</Badge>
    }
    return <Badge variant="secondary">Medium Confidence</Badge>
  }

  if (courses.length === 0) {
    return (
      <Card>
        <CardContent className="p-6 text-center text-gray-500">
          No courses found. Please check your transcript text.
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Parsed Courses</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {courses.map((course, index) => (
            <div
              key={index}
              className={`p-4 border rounded-lg ${
                lowConfidence.includes(index) ? 'border-yellow-200 bg-yellow-50' : 'border-gray-200'
              }`}
            >
              {editingIndex === index ? (
                <div className="space-y-3">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium">Course Code</label>
                      <Input
                        value={editData?.code || ''}
                        onChange={(e) => setEditData({ ...editData!, code: e.target.value })}
                        className="mt-1"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium">Credits</label>
                      <Input
                        type="number"
                        step="0.5"
                        value={editData?.credits || ''}
                        onChange={(e) => setEditData({ ...editData!, credits: parseFloat(e.target.value) || undefined })}
                        className="mt-1"
                      />
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-medium">Title</label>
                    <Input
                      value={editData?.title || ''}
                      onChange={(e) => setEditData({ ...editData!, title: e.target.value })}
                      className="mt-1"
                    />
                  </div>
                  <div>
                    <label className="text-sm font-medium">Grade</label>
                    <Input
                      value={editData?.grade || ''}
                      onChange={(e) => setEditData({ ...editData!, grade: e.target.value })}
                      className="mt-1"
                    />
                  </div>
                  <div className="flex gap-2">
                    <Button size="sm" onClick={saveEdit}>
                      <Check className="h-4 w-4 mr-1" />
                      Save
                    </Button>
                    <Button size="sm" variant="outline" onClick={cancelEdit}>
                      <X className="h-4 w-4 mr-1" />
                      Cancel
                    </Button>
                  </div>
                </div>
              ) : (
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className="font-mono font-semibold text-lg">{course.code}</span>
                      {getConfidenceBadge(course.confidence, index)}
                    </div>
                    <div className="grid grid-cols-2 gap-4 text-sm text-gray-600">
                      <div>
                        <span className="font-medium">Title:</span> {course.title || 'N/A'}
                      </div>
                      <div>
                        <span className="font-medium">Credits:</span> {course.credits || 'N/A'}
                      </div>
                      <div>
                        <span className="font-medium">Grade:</span> {course.grade || 'N/A'}
                      </div>
                      <div>
                        <span className="font-medium">Confidence:</span> {(course.confidence * 100).toFixed(1)}%
                      </div>
                    </div>
                  </div>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => startEdit(index)}
                  >
                    <Edit className="h-4 w-4" />
                  </Button>
                </div>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}



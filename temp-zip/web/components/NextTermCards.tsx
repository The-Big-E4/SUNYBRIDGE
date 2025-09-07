// path: ./web/components/NextTermCards.tsx
'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { BookOpen, Clock, Target } from 'lucide-react'

interface SuggestedCourse {
  source_course_code: string
  title: string
  credits: number
  reason: string
}

interface NextTermCardsProps {
  suggestedCourses: SuggestedCourse[]
}

export default function NextTermCards({ suggestedCourses }: NextTermCardsProps) {
  const totalCredits = suggestedCourses.reduce((sum, course) => sum + course.credits, 0)

  const getReasonBadge = (reason: string) => {
    if (reason.includes('exact requirement')) {
      return <Badge variant="destructive">Exact Requirement</Badge>
    } else if (reason.includes('bucket')) {
      return <Badge variant="warning">Bucket Requirement</Badge>
    } else if (reason.includes('prerequisite')) {
      return <Badge variant="secondary">Prerequisite</Badge>
    } else {
      return <Badge variant="outline">Recommended</Badge>
    }
  }

  if (suggestedCourses.length === 0) {
    return (
      <Card>
        <CardContent className="p-6 text-center text-gray-500">
          <BookOpen className="h-12 w-12 mx-auto mb-4 text-gray-400" />
          <h3 className="text-lg font-semibold mb-2">No Course Recommendations</h3>
          <p>Unable to generate course recommendations. Please check your program selection or contact an advisor.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      {/* Summary Card */}
      <Card className="bg-blue-50 border-blue-200">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-blue-800">
            <Target className="h-5 w-5" />
            Next Semester Plan Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-2xl font-bold text-blue-600">{suggestedCourses.length}</div>
              <div className="text-sm text-blue-700">Courses Recommended</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-blue-600">{totalCredits}</div>
              <div className="text-sm text-blue-700">Total Credits</div>
            </div>
          </div>
          <div className="mt-4 p-3 bg-blue-100 rounded-lg">
            <div className="text-sm text-blue-800">
              <strong>Target Range:</strong> 12-16 credits per semester
              {totalCredits < 12 && (
                <span className="text-orange-600 ml-2">(Consider adding more courses)</span>
              )}
              {totalCredits > 16 && (
                <span className="text-red-600 ml-2">(Consider reducing course load)</span>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Individual Course Cards */}
      <div className="grid gap-4">
        {suggestedCourses.map((course, index) => (
          <Card key={index} className="hover:shadow-md transition-shadow">
            <CardHeader className="pb-3">
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-lg font-mono">{course.source_course_code}</CardTitle>
                  <div className="text-sm text-gray-600 mt-1">{course.title}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="outline" className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    {course.credits} credits
                  </Badge>
                  {getReasonBadge(course.reason)}
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-sm text-gray-700">
                <strong>Why this course:</strong> {course.reason}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Additional Notes */}
      <Card className="bg-gray-50">
        <CardContent className="p-4">
          <div className="text-sm text-gray-600">
            <strong>Note:</strong> These recommendations are based on your current transcript and program requirements. 
            Always verify course availability and prerequisites with your academic advisor before registering.
          </div>
        </CardContent>
      </Card>
    </div>
  )
}



// path: ./web/components/MappedTable.tsx
'use client'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { CheckCircle, XCircle, AlertCircle, ExternalLink } from 'lucide-react'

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

interface MappedTableProps {
  mappedCourses: MappedCourse[]
}

export default function MappedTable({ mappedCourses }: MappedTableProps) {
  const getStatusBadge = (status: string, minGradeOk: boolean) => {
    switch (status) {
      case 'equivalent':
        return minGradeOk ? 
          <Badge variant="success" className="flex items-center gap-1">
            <CheckCircle className="h-3 w-3" />
            Direct Match
          </Badge> :
          <Badge variant="warning" className="flex items-center gap-1">
            <AlertCircle className="h-3 w-3" />
            Grade Too Low
          </Badge>
      case 'bucketed':
        return <Badge variant="secondary" className="flex items-center gap-1">
          <AlertCircle className="h-3 w-3" />
          Bucket Match
        </Badge>
      case 'no_match':
        return <Badge variant="destructive" className="flex items-center gap-1">
          <XCircle className="h-3 w-3" />
          No Match
        </Badge>
      default:
        return <Badge variant="secondary">{status}</Badge>
    }
  }

  const getGradeBadge = (grade?: string, minGradeOk?: boolean) => {
    if (!grade) return null
    
    if (minGradeOk === false) {
      return <Badge variant="destructive">Grade: {grade}</Badge>
    }
    
    return <Badge variant="outline">Grade: {grade}</Badge>
  }

  if (mappedCourses.length === 0) {
    return (
      <Card>
        <CardContent className="p-6 text-center text-gray-500">
          No course mappings found.
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Course Mappings</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {mappedCourses.map((mapped, index) => (
            <div key={index} className="p-4 border rounded-lg border-gray-200">
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="font-mono font-semibold text-lg">{mapped.source.code}</span>
                    {getStatusBadge(mapped.status, mapped.min_grade_ok)}
                    {getGradeBadge(mapped.source.grade, mapped.min_grade_ok)}
                  </div>
                  <div className="text-sm text-gray-600 mb-2">
                    <div><span className="font-medium">Source:</span> {mapped.source.title || 'N/A'}</div>
                    {mapped.source.credits && (
                      <div><span className="font-medium">Credits:</span> {mapped.source.credits}</div>
                    )}
                  </div>
                </div>
                {mapped.citation_url && (
                  <a
                    href={mapped.citation_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-600 hover:text-blue-800"
                  >
                    <ExternalLink className="h-4 w-4" />
                  </a>
                )}
              </div>

              {mapped.target ? (
                <div className="bg-green-50 p-3 rounded border-l-4 border-green-400">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-mono font-semibold text-green-800">{mapped.target.code}</span>
                    <span className="text-sm text-green-600">→</span>
                  </div>
                  <div className="text-sm text-green-700">
                    <div><span className="font-medium">Target:</span> {mapped.target.title}</div>
                    <div><span className="font-medium">Credits:</span> {mapped.target.credits}</div>
                  </div>
                </div>
              ) : (
                <div className="bg-red-50 p-3 rounded border-l-4 border-red-400">
                  <div className="text-sm text-red-700">
                    <span className="font-medium">No equivalent course found at target school</span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}



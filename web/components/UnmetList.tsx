// path: ./web/components/UnmetList.tsx
'use client'

import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { AlertTriangle, BookOpen, Calculator, Target } from 'lucide-react'

interface UnmetRequirement {
  type: 'exact' | 'bucket' | 'credit_total'
  detail: any
}

interface UnmetListProps {
  unmetRequirements: UnmetRequirement[]
}

export default function UnmetList({ unmetRequirements }: UnmetListProps) {
  const getRequirementIcon = (type: string) => {
    switch (type) {
      case 'exact':
        return <Target className="h-5 w-5" />
      case 'bucket':
        return <BookOpen className="h-5 w-5" />
      case 'credit_total':
        return <Calculator className="h-5 w-5" />
      default:
        return <AlertTriangle className="h-5 w-5" />
    }
  }

  const getRequirementBadge = (type: string) => {
    switch (type) {
      case 'exact':
        return <Badge variant="destructive">Exact Course Required</Badge>
      case 'bucket':
        return <Badge variant="warning">Bucket Requirement</Badge>
      case 'credit_total':
        return <Badge variant="secondary">Credit Requirement</Badge>
      default:
        return <Badge variant="outline">{type}</Badge>
    }
  }

  const renderExactRequirement = (detail: any) => (
    <div className="space-y-2">
      <div className="font-medium text-red-800">Missing Required Course:</div>
      <div className="font-mono text-lg text-red-600">{detail.required_course}</div>
      {detail.requirement && (
        <div className="text-sm text-gray-600">
          <div>Requirement: {JSON.stringify(detail.requirement, null, 2)}</div>
        </div>
      )}
    </div>
  )

  const renderBucketRequirement = (detail: any) => (
    <div className="space-y-2">
      <div className="font-medium text-yellow-800">Bucket: {detail.bucket_name}</div>
      <div className="text-sm text-gray-600">
        <div>Required Credits: {detail.required_credits}</div>
        <div>Earned Credits: {detail.earned_credits}</div>
        <div>Still Needed: {detail.required_credits - detail.earned_credits}</div>
      </div>
      {detail.bucket_info && detail.bucket_info.courses && (
        <div className="text-sm">
          <div className="font-medium text-gray-700 mb-1">Available Courses:</div>
          <div className="flex flex-wrap gap-1">
            {detail.bucket_info.courses.map((course: string, index: number) => (
              <Badge key={index} variant="outline" className="text-xs">
                {course}
              </Badge>
            ))}
          </div>
        </div>
      )}
    </div>
  )

  const renderCreditRequirement = (detail: any) => (
    <div className="space-y-2">
      <div className="font-medium text-gray-800">Total Credit Requirement</div>
      <div className="text-sm text-gray-600">
        <div>Required Credits: {detail.required_credits}</div>
        <div>Earned Credits: {detail.earned_credits}</div>
        <div>Still Needed: {detail.required_credits - detail.earned_credits}</div>
      </div>
    </div>
  )

  const renderRequirement = (req: UnmetRequirement) => {
    switch (req.type) {
      case 'exact':
        return renderExactRequirement(req.detail)
      case 'bucket':
        return renderBucketRequirement(req.detail)
      case 'credit_total':
        return renderCreditRequirement(req.detail)
      default:
        return <div className="text-sm text-gray-600">{JSON.stringify(req.detail, null, 2)}</div>
    }
  }

  if (unmetRequirements.length === 0) {
    return (
      <Card>
        <CardContent className="p-6 text-center">
          <div className="text-green-600 mb-2">
            <svg className="h-12 w-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-green-800 mb-2">All Requirements Met!</h3>
          <p className="text-gray-600">Great job! You've satisfied all the program requirements.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <AlertTriangle className="h-5 w-5 text-orange-500" />
          Unmet Requirements ({unmetRequirements.length})
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {unmetRequirements.map((req, index) => (
            <div key={index} className="p-4 border rounded-lg border-orange-200 bg-orange-50">
              <div className="flex items-start gap-3">
                <div className="text-orange-600 mt-1">
                  {getRequirementIcon(req.type)}
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-3">
                    {getRequirementBadge(req.type)}
                  </div>
                  {renderRequirement(req)}
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}



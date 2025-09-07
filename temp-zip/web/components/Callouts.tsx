// path: ./web/components/Callouts.tsx
'use client'

import { Alert, AlertDescription } from '@/components/ui/alert'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { CheckCircle, AlertTriangle, Info } from 'lucide-react'

interface GPARule {
  required?: number
  user_estimate?: number
  ok?: boolean
}

interface ResidencyRule {
  min_at_target: number
  est_remaining: number
}

interface CalloutsProps {
  gpaRule: GPARule
  residencyRule: ResidencyRule
}

export default function Callouts({ gpaRule, residencyRule }: CalloutsProps) {
  const getGPABadge = (gpa: number | undefined, required: number | undefined, ok: boolean | undefined) => {
    if (gpa === undefined || required === undefined) {
      return <Badge variant="secondary">GPA: Not Calculated</Badge>
    }
    
    if (ok === true) {
      return <Badge variant="success">GPA: {gpa.toFixed(2)} ✓</Badge>
    } else if (ok === false) {
      return <Badge variant="destructive">GPA: {gpa.toFixed(2)} ✗</Badge>
    }
    
    return <Badge variant="outline">GPA: {gpa.toFixed(2)}</Badge>
  }

  const getResidencyBadge = (remaining: number) => {
    if (remaining === 0) {
      return <Badge variant="success">Residency: Complete ✓</Badge>
    } else if (remaining <= 15) {
      return <Badge variant="warning">Residency: {remaining} credits needed</Badge>
    } else {
      return <Badge variant="destructive">Residency: {remaining} credits needed</Badge>
    }
  }

  return (
    <div className="space-y-4">
      {/* GPA Rule */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CheckCircle className="h-5 w-5" />
            GPA Requirements
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              {getGPABadge(gpaRule.user_estimate, gpaRule.required, gpaRule.ok)}
              {gpaRule.required && (
                <span className="text-sm text-gray-600">
                  Required: {gpaRule.required.toFixed(2)}
                </span>
              )}
            </div>
            
            {gpaRule.ok === false && (
              <Alert className="border-red-200 bg-red-50">
                <AlertTriangle className="h-4 w-4 text-red-600" />
                <AlertDescription className="text-red-800">
                  Your estimated GPA ({gpaRule.user_estimate?.toFixed(2)}) is below the required minimum ({gpaRule.required?.toFixed(2)}). 
                  Consider retaking courses or improving your grades.
                </AlertDescription>
              </Alert>
            )}
            
            {gpaRule.ok === true && (
              <Alert className="border-green-200 bg-green-50">
                <CheckCircle className="h-4 w-4 text-green-600" />
                <AlertDescription className="text-green-800">
                  Great! Your estimated GPA meets the program requirements.
                </AlertDescription>
              </Alert>
            )}
            
            {gpaRule.ok === undefined && gpaRule.user_estimate !== undefined && (
              <Alert>
                <Info className="h-4 w-4" />
                <AlertDescription>
                  GPA calculated from transferable courses. Verify with your academic advisor.
                </AlertDescription>
              </Alert>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Residency Rule */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Info className="h-5 w-5" />
            Residency Requirements
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              {getResidencyBadge(residencyRule.est_remaining)}
              <span className="text-sm text-gray-600">
                Minimum: {residencyRule.min_at_target} credits at target school
              </span>
            </div>
            
            {residencyRule.est_remaining > 0 && (
              <Alert className="border-blue-200 bg-blue-50">
                <Info className="h-4 w-4 text-blue-600" />
                <AlertDescription className="text-blue-800">
                  You need to complete {residencyRule.est_remaining} more credits at the target school to meet residency requirements.
                </AlertDescription>
              </Alert>
            )}
            
            {residencyRule.est_remaining === 0 && (
              <Alert className="border-green-200 bg-green-50">
                <CheckCircle className="h-4 w-4 text-green-600" />
                <AlertDescription className="text-green-800">
                  Excellent! You've met the residency requirement.
                </AlertDescription>
              </Alert>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}



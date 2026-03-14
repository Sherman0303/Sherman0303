import React from 'react';
import { Card, CardContent } from '@/components/ui/card';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { 
  Calculator, Ruler, Check, AlertTriangle, 
  Target, Thermometer, Wind, Info
} from 'lucide-react';

/**
 * Analysis Mode Selector Component
 * Allows users to choose between Estimated and Measurement-Based analysis
 */
const AnalysisModeSelector = ({ 
  selectedMode, 
  onModeChange,
  hasMeasurements = false,
  className = ""
}) => {
  const modes = [
    {
      id: 'estimated',
      name: 'Estimated Analysis',
      shortName: 'Estimated',
      icon: Calculator,
      description: 'Model-based analysis using building typology assumptions',
      accuracy: '50-80%',
      accuracyColor: 'bg-yellow-500',
      dataRequired: [
        'Building type and age',
        'Construction type',
        'Location and climate',
        'Basic dimensions'
      ],
      suitableFor: 'Quick assessments, initial screening, budget estimation',
      badge: 'No measurements needed',
      badgeColor: 'bg-blue-500/10 text-blue-600'
    },
    {
      id: 'measurement_based',
      name: 'Measurement-Based Analysis',
      shortName: 'Calibrated',
      icon: Ruler,
      description: 'Calibrated analysis using real measurements from site visits',
      accuracy: '75-95%',
      accuracyColor: 'bg-green-500',
      dataRequired: [
        'All estimated mode data',
        'Blower door test (ACH50)',
        'Thermal imaging (optional)',
        'Site inspection notes'
      ],
      suitableFor: 'Detailed retrofit planning, specifications, guarantees',
      badge: hasMeasurements ? 'Measurements available' : 'Add measurements below',
      badgeColor: hasMeasurements ? 'bg-green-500/10 text-green-600' : 'bg-amber-500/10 text-amber-600',
      requiresMeasurements: false  // Allow selection without measurements - they can add them after
    }
  ];

  return (
    <div className={className}>
      <div className="flex items-center gap-2 mb-3">
        <Target className="w-4 h-4 text-primary" />
        <Label className="text-sm font-semibold">Analysis Mode</Label>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {modes.map((mode) => {
          const Icon = mode.icon;
          const isSelected = selectedMode === mode.id;
          // Always allow selection - measurements can be added after selecting mode
          const isDisabled = false;
          
          return (
            <Card 
              key={mode.id}
              className={`relative cursor-pointer transition-all ${
                isSelected 
                  ? 'border-primary ring-2 ring-primary/20' 
                  : 'border-border hover:border-primary/50'
              }`}
              onClick={() => onModeChange(mode.id)}
              data-testid={`analysis-mode-${mode.id}`}
            >
              <CardContent className="p-4">
                {/* Selection indicator */}
                {isSelected && (
                  <div className="absolute top-3 right-3">
                    <div className="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                      <Check className="w-3 h-3 text-primary-foreground" />
                    </div>
                  </div>
                )}
                
                {/* Header */}
                <div className="flex items-start gap-3 mb-3">
                  <div className={`p-2 rounded-lg ${isSelected ? 'bg-primary/10' : 'bg-muted'}`}>
                    <Icon className={`w-5 h-5 ${isSelected ? 'text-primary' : 'text-muted-foreground'}`} />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-sm">{mode.name}</h3>
                    <p className="text-xs text-muted-foreground mt-0.5">{mode.description}</p>
                  </div>
                </div>
                
                {/* Accuracy indicator */}
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-xs text-muted-foreground">Accuracy:</span>
                  <div className="flex items-center gap-1.5">
                    <div className={`w-2 h-2 rounded-full ${mode.accuracyColor}`}></div>
                    <span className="text-xs font-medium">{mode.accuracy}</span>
                  </div>
                </div>
                
                {/* Badge */}
                <Badge variant="secondary" className={`text-xs ${mode.badgeColor}`}>
                  {mode.badge}
                </Badge>
                
                {/* Measurement prompt for measurement-based mode */}
                {mode.id === 'measurement_based' && isSelected && !hasMeasurements && (
                  <div className="mt-3 flex items-center gap-2 text-xs text-amber-600 bg-amber-50 p-2 rounded">
                    <AlertTriangle className="w-3 h-3 flex-shrink-0" />
                    <span>Add measurement data below (blower door, thermal imaging) for calibrated results</span>
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>
      
      {/* Accuracy indicator for selected mode */}
      <div className="mt-4 p-3 bg-muted/50 rounded-lg">
        <div className="flex items-start gap-2">
          <Info className="w-4 h-4 text-muted-foreground mt-0.5" />
          <div className="text-xs text-muted-foreground">
            {selectedMode === 'estimated' ? (
              <>
                <strong>Estimated mode</strong> uses typical assumptions based on building age and type. 
                Results are suitable for initial assessments. For higher accuracy, add measurement data 
                (blower door test, thermal imaging) and switch to Measurement-Based mode.
              </>
            ) : (
              <>
                <strong>Measurement-Based mode</strong> calibrates calculations using your actual 
                measurement data. This provides higher confidence results suitable for detailed 
                retrofit specifications and performance guarantees.
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

/**
 * Accuracy Level Display Component
 * Shows the current accuracy level based on data availability
 */
export const AccuracyLevelDisplay = ({ 
  mode,
  hasBlowerDoor = false,
  hasThermalImaging = false,
  hasSiteInspection = false,
  dataCompleteness = 50,
  className = ""
}) => {
  // Determine accuracy level
  let level, confidence, description, color;
  
  if (mode === 'estimated') {
    if (dataCompleteness >= 80) {
      level = 'Medium';
      confidence = '65-80%';
      description = 'Based on detailed building characteristics';
      color = 'text-yellow-500';
    } else {
      level = 'Low';
      confidence = '50-65%';
      description = 'Based on basic assumptions';
      color = 'text-orange-500';
    }
  } else {
    const measurementCount = [hasBlowerDoor, hasThermalImaging, hasSiteInspection].filter(Boolean).length;
    if (measurementCount >= 2) {
      level = 'High';
      confidence = '85-95%';
      description = 'Fully calibrated with measurements';
      color = 'text-green-500';
    } else {
      level = 'Medium-High';
      confidence = '75-85%';
      description = 'Calibrated with partial measurements';
      color = 'text-lime-500';
    }
  }

  return (
    <div className={`flex items-center gap-3 ${className}`}>
      <div className="flex items-center gap-1.5">
        <Target className={`w-4 h-4 ${color}`} />
        <span className="text-sm font-medium">Analysis Accuracy:</span>
      </div>
      <Badge variant="outline" className={color}>
        {level} ({confidence})
      </Badge>
    </div>
  );
};

/**
 * Measurement Data Status Component
 * Shows which measurements are available
 */
export const MeasurementDataStatus = ({
  blowerDoorValue = null,
  hasThermalImaging = false,
  hasSiteInspection = false,
  className = ""
}) => {
  const measurements = [
    {
      id: 'blower_door',
      name: 'Blower Door Test',
      icon: Wind,
      available: blowerDoorValue !== null,
      value: blowerDoorValue ? `${blowerDoorValue} ACH50` : null
    },
    {
      id: 'thermal_imaging',
      name: 'Thermal Imaging',
      icon: Thermometer,
      available: hasThermalImaging,
      value: hasThermalImaging ? 'Available' : null
    },
    {
      id: 'site_inspection',
      name: 'Site Inspection',
      icon: Check,
      available: hasSiteInspection,
      value: hasSiteInspection ? 'Completed' : null
    }
  ];

  return (
    <div className={`grid grid-cols-3 gap-2 ${className}`}>
      {measurements.map((m) => {
        const Icon = m.icon;
        return (
          <div 
            key={m.id}
            className={`flex items-center gap-2 p-2 rounded-lg text-xs ${
              m.available 
                ? 'bg-green-500/10 text-green-700' 
                : 'bg-muted text-muted-foreground'
            }`}
          >
            <Icon className="w-3.5 h-3.5" />
            <span className="truncate">{m.available ? m.value || m.name : m.name}</span>
          </div>
        );
      })}
    </div>
  );
};

export default AnalysisModeSelector;

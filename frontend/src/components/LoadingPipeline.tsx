import { Loader2, CheckCircle2, Circle } from "lucide-react";

interface LoadingPipelineProps {
  stage: 'idle' | 'analyzing' | 'icp' | 'discovering' | 'scoring' | 'complete';
}

const stages = [
  { id: 'analyzing', label: 'Analyzing Product' },
  { id: 'icp', label: 'Generating ICP' },
  { id: 'discovering', label: 'Finding Companies' },
  { id: 'scoring', label: 'Scoring Leads' },
];

export function LoadingPipeline({ stage }: LoadingPipelineProps) {
  if (stage === 'idle') return null;

  const getStageStatus = (currentStageId: string) => {
    const stageIndex = stages.findIndex(s => s.id === currentStageId);
    const currentIndex = stages.findIndex(s => s.id === stage);
    if (stageIndex < currentIndex || stage === 'complete') return 'done';
    if (stageIndex === currentIndex) return 'active';
    return 'pending';
  };

  return (
    <div className="p-6 bg-black/40 backdrop-blur-md rounded-2xl border border-white/10 space-y-4 shadow-xl">
      <h3 className="text-lg font-semibold text-white mb-4">AI Pipeline Active</h3>
      <div className="space-y-4">
        {stages.map((s) => {
          const status = getStageStatus(s.id);
          return (
            <div key={s.id} className="flex items-center space-x-3">
              {status === 'done' && <CheckCircle2 className="w-5 h-5 text-green-400" />}
              {status === 'active' && <Loader2 className="w-5 h-5 text-indigo-400 animate-spin" />}
              {status === 'pending' && <Circle className="w-5 h-5 text-gray-600" />}
              <span className={`font-medium ${status === 'active' ? 'text-indigo-400' : status === 'done' ? 'text-green-400' : 'text-gray-500'}`}>
                {s.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

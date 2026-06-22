import { ProductAnalysis } from "@/types/productAnalysis";
import { Badge } from "@/components/ui/badge";

export function ProductAnalysisCard({ data }: { data: ProductAnalysis }) {
  if (!data) return null;
  return (
    <div className="p-6 bg-white/5 backdrop-blur-lg rounded-2xl border border-white/10 shadow-xl">
      <h3 className="text-xl font-bold text-white mb-4">Product Analysis</h3>
      <div className="space-y-4 text-sm text-gray-300">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <span className="font-semibold text-gray-400 block mb-1">Category</span>
            {data.product_category}
          </div>
          <div>
            <span className="font-semibold text-gray-400 block mb-1">Type</span>
            <Badge variant="outline" className="text-indigo-300 border-indigo-500/30">{data.product_type}</Badge>
          </div>
          <div>
            <span className="font-semibold text-gray-400 block mb-1">Deployment</span>
            {data.deployment_model}
          </div>
        </div>
        
        <div>
          <span className="font-semibold text-gray-400 block mb-2">Core Capabilities</span>
          <div className="flex flex-wrap gap-2">
            {data.core_capabilities.map((c, i) => <Badge key={i} className="bg-white/10 hover:bg-white/20 text-gray-200 border-0">{c}</Badge>)}
          </div>
        </div>

        <div>
          <span className="font-semibold text-gray-400 block mb-2">Problems Solved</span>
          <ul className="list-disc pl-4 space-y-1">
            {data.problems_solved.map((p, i) => <li key={i}>{p}</li>)}
          </ul>
        </div>
      </div>
    </div>
  );
}

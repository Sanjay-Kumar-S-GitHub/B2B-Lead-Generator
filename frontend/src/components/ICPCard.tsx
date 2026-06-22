import { ICP } from "@/types/icp";
import { Badge } from "@/components/ui/badge";

export function ICPCard({ data }: { data: ICP }) {
  if (!data) return null;
  return (
    <div className="p-6 bg-white/5 backdrop-blur-lg rounded-2xl border border-white/10 shadow-xl">
      <h3 className="text-xl font-bold text-white mb-4">Ideal Customer Profile</h3>
      <div className="space-y-5 text-sm text-gray-300">
        
        <div>
          <span className="font-semibold text-indigo-400 block mb-2">Industries</span>
          <div className="flex flex-wrap gap-2">
            {data.industries.map((ind, i) => <Badge key={i} className="bg-indigo-500/20 text-indigo-200 border-indigo-500/30 hover:bg-indigo-500/30 capitalize">{ind}</Badge>)}
            {data.sub_industries.map((sub, i) => <Badge key={i} variant="outline" className="text-gray-300 border-white/10 capitalize">{sub}</Badge>)}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <span className="font-semibold text-gray-400 block mb-2">Buyer Personas</span>
            <ul className="list-disc pl-4 space-y-1">
              {data.buyer_personas.map((p, i) => <li key={i} className="capitalize">{p}</li>)}
            </ul>
          </div>
          <div>
            <span className="font-semibold text-gray-400 block mb-2">Company Size</span>
            <span className="text-gray-200">{data.company_size.min_employees} - {data.company_size.max_employees} employees</span>
          </div>
        </div>

        <div>
          <span className="font-semibold text-red-400 block mb-2">Pain Points</span>
          <div className="flex flex-wrap gap-2">
            {data.pain_points.map((p, i) => <Badge key={i} variant="secondary" className="bg-red-500/10 text-red-300 hover:bg-red-500/20 border-0">{p}</Badge>)}
          </div>
        </div>
        
      </div>
    </div>
  );
}

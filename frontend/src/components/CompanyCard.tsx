import { Lead } from "@/types/lead";
import { Badge } from "@/components/ui/badge";
import { ExternalLink, CheckCircle2, XCircle, Info } from "lucide-react";

export function CompanyCard({ lead }: { lead: Lead }) {
  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-emerald-400 bg-emerald-400/10 border-emerald-400/30";
    if (score >= 50) return "text-amber-400 bg-amber-400/10 border-amber-400/30";
    return "text-rose-400 bg-rose-400/10 border-rose-400/30";
  };

  return (
    <div className="p-6 bg-white/5 backdrop-blur-lg rounded-2xl border border-white/10 hover:border-white/20 transition-all shadow-xl">
      <div className="flex justify-between items-start mb-6">
        <div>
          <h3 className="text-2xl font-bold text-white flex items-center gap-2">
            {lead.company_name}
            {lead.website && (
              <a href={lead.website} target="_blank" rel="noreferrer" className="text-gray-400 hover:text-indigo-400 transition-colors">
                <ExternalLink className="w-4 h-4" />
              </a>
            )}
          </h3>
          <div className="flex items-center gap-3 mt-2 text-sm text-gray-400">
            <span>{lead.industry}</span>
            <span>•</span>
            <span>{lead.location}</span>
            <span>•</span>
            <span className="capitalize">Source: {lead.source}</span>
          </div>
        </div>
        <div className="flex flex-col items-end">
          <Badge className={`text-lg px-3 py-1 ${getScoreColor(lead.final_score)}`}>
            {lead.final_score} / 100
          </Badge>
          <div className="text-xs text-gray-500 mt-2 font-medium flex gap-3">
            <span>Rule: {lead.rule_score}</span>
            <span>Embedding: {lead.embedding_score.toFixed(0)}</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 text-sm">
        <div className="space-y-4">
          <div>
            <h4 className="flex items-center gap-2 font-semibold text-emerald-400 mb-2">
              <CheckCircle2 className="w-4 h-4" /> Google Categories
            </h4>
            <div className="flex flex-wrap gap-2 text-gray-300">
              {lead.google_categories && lead.google_categories.length > 0 
                ? lead.google_categories.map((c, i) => <Badge variant="secondary" key={i} className="capitalize text-xs font-normal border-white/10">{c.replace(/_/g, ' ')}</Badge>) 
                : <span className="text-gray-500">No categories found</span>}
            </div>
          </div>
        </div>
        
        <div className="bg-black/30 rounded-xl p-5 border border-white/5">
          <h4 className="flex items-center gap-2 font-semibold text-indigo-300 mb-3">
            <Info className="w-4 h-4" /> Extracted Website Text
          </h4>
          <p className="text-gray-300 leading-relaxed truncate whitespace-normal line-clamp-4">
            {lead.website_text || 'No website text available.'}
          </p>
        </div>
      </div>
    </div>
  );
}

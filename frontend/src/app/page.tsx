'use client';

import { useState } from 'react';
import { useMutation, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { api } from '@/services/api';
import { ProductAnalysis } from '@/types/productAnalysis';
import { ICP } from '@/types/icp';
import { Company } from '@/types/company';
import { Lead } from '@/types/lead';

import { ProductForm } from '@/components/ProductForm';
import { LoadingPipeline } from '@/components/LoadingPipeline';
import { ProductAnalysisCard } from '@/components/ProductAnalysisCard';
import { ICPCard } from '@/components/ICPCard';
import { CompanyCard } from '@/components/CompanyCard';

const queryClient = new QueryClient();

function Dashboard() {
  const [pipelineStage, setPipelineStage] = useState<'idle' | 'analyzing' | 'icp' | 'discovering' | 'scoring' | 'complete'>('idle');
  
  const [productData, setProductData] = useState<ProductAnalysis | null>(null);
  const [icpData, setIcpData] = useState<ICP | null>(null);
  const [leads, setLeads] = useState<Lead[]>([]);

  const analyzeProductMutation = useMutation({
    mutationFn: (desc: string) => api.analyzeProduct(desc),
  });

  const generateIcpMutation = useMutation({
    mutationFn: (analysis: ProductAnalysis) => api.generateICP(analysis),
  });

  const discoverCompaniesMutation = useMutation({
    mutationFn: ({ location, icp }: { location: string, icp: ICP }) => api.discoverCompanies(location, icp),
  });

  const scoreCompaniesMutation = useMutation({
    mutationFn: ({ icp, companies }: { icp: ICP, companies: Company[] }) => api.scoreCompanies(icp, companies),
  });

  const runPipeline = async (description: string, location: string) => {
    try {
      setProductData(null);
      setIcpData(null);
      setLeads([]);
      
      setPipelineStage('analyzing');
      const analysis = await analyzeProductMutation.mutateAsync(description);
      setProductData(analysis);
      console.log("=== Product Analysis Output ===", analysis);

      setPipelineStage('icp');
      const icp = await generateIcpMutation.mutateAsync(analysis);
      setIcpData(icp);
      console.log("=== ICP Output ===", icp);

      setPipelineStage('discovering');
      const companies = await discoverCompaniesMutation.mutateAsync({ location, icp });

      setPipelineStage('scoring');
      const finalLeads = await scoreCompaniesMutation.mutateAsync({ icp, companies });

      setLeads(finalLeads);
      console.log("=== Companies Found (with Lead Scores) ===", finalLeads);
      setPipelineStage('complete');
    } catch (error) {
      console.error("Pipeline failed:", error);
      setPipelineStage('idle');
      alert("Pipeline encountered an error. Check console.");
    }
  };

  return (
    <div className="min-h-screen bg-[#0a0a0a] bg-[radial-gradient(ellipse_80%_80%_at_50%_-20%,rgba(120,119,198,0.2),rgba(255,255,255,0))] text-white p-6 lg:p-12 font-sans selection:bg-indigo-500/30">
      <div className="max-w-7xl mx-auto space-y-12">
        <header className="text-center space-y-4 pt-10 pb-8">
          <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight bg-gradient-to-br from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent pb-2">
            AI-Powered B2B Lead Discovery
          </h1>
          <p className="text-lg text-gray-400 max-w-2xl mx-auto font-medium">
            Describe your product and discover high-intent companies likely to buy it. Our AI orchestrates the entire pipeline.
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
          {/* Left Column: Inputs & Pipeline Progress */}
          <div className="lg:col-span-5 xl:col-span-4 space-y-6">
            <ProductForm onSubmit={runPipeline} isLoading={pipelineStage !== 'idle' && pipelineStage !== 'complete'} />
            <LoadingPipeline stage={pipelineStage} />
            {productData && <ProductAnalysisCard data={productData} />}
            {icpData && <ICPCard data={icpData} />}
          </div>

          {/* Right Column: Lead Results */}
          <div className="lg:col-span-7 xl:col-span-8">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-3">
              <span className="w-8 h-8 rounded-full bg-indigo-500/20 text-indigo-400 flex items-center justify-center text-sm border border-indigo-500/30">
                {leads.length}
              </span>
              Suggested Leads
            </h2>
            
            {leads.length > 0 ? (
              <div className="space-y-6">
                {leads.map((lead, idx) => (
                  <CompanyCard key={idx} lead={lead} />
                ))}
              </div>
            ) : (
              <div className="h-[30rem] flex flex-col items-center justify-center border border-dashed border-white/10 rounded-2xl text-gray-500 bg-white/5 backdrop-blur-sm">
                {pipelineStage === 'idle' ? 'Enter a description to generate targeted leads' : 'Processing your pipeline...'}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Dashboard />
    </QueryClientProvider>
  );
}

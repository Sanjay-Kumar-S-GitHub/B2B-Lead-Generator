import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

interface ProductFormProps {
  onSubmit: (description: string, location: string) => void;
  isLoading: boolean;
}

export function ProductForm({ onSubmit, isLoading }: ProductFormProps) {
  const [description, setDescription] = useState('');
  const [location, setLocation] = useState('');

  return (
    <div className="p-6 bg-white/5 backdrop-blur-lg rounded-2xl border border-white/10 shadow-xl space-y-6">
      <div className="space-y-2">
        <Label htmlFor="description" className="text-gray-200">Product Description</Label>
        <Textarea 
          id="description"
          placeholder="e.g. Predictive maintenance software for factories..." 
          className="h-32 bg-black/20 border-white/10 text-white placeholder:text-gray-500 focus-visible:ring-indigo-500"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
      </div>
      <div className="space-y-2">
        <Label htmlFor="location" className="text-gray-200">Target Location</Label>
        <Input 
          id="location"
          placeholder="e.g. Chennai, India" 
          className="bg-black/20 border-white/10 text-white placeholder:text-gray-500 focus-visible:ring-indigo-500"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        />
      </div>
      <Button 
        onClick={() => onSubmit(description, location)} 
        disabled={isLoading || !description || !location}
        className="w-full bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-600 hover:to-purple-700 text-white font-medium shadow-lg transition-all border-0"
      >
        {isLoading ? 'Processing Pipeline...' : 'Generate Leads'}
      </Button>
    </div>
  );
}

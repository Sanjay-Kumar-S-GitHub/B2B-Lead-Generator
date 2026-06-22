import axios from 'axios';
import { ProductAnalysis } from '../types/productAnalysis';
import { ICP } from '../types/icp';
import { Company } from '../types/company';
import { ScoredCompany } from '../types/lead';

const apiClient = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  analyzeProduct: async (productDescription: string): Promise<ProductAnalysis> => {
    const response = await apiClient.post('/analyze-product', { product_description: productDescription });
    return response.data;
  },

  generateICP: async (productAnalysis: ProductAnalysis): Promise<ICP> => {
    const response = await apiClient.post('/generate-icp', productAnalysis);
    return response.data;
  },

  discoverCompanies: async (location: string, icp: ICP): Promise<Company[]> => {
    const response = await apiClient.post('/discover-companies', { location, icp });
    return response.data;
  },

  scoreCompanies: async (icp: ICP, companies: Company[]): Promise<ScoredCompany[]> => {
    const response = await apiClient.post('/score-companies', { icp, companies });
    return response.data;
  },
};

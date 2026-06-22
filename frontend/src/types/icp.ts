export interface CompanySize {
  min_employees: number;
  max_employees: number;
}

export interface ICP {
  industries: string[];
  sub_industries: string[];
  company_size: CompanySize;
  buyer_personas: string[];
  decision_makers: string[];
  pain_points: string[];
  buying_triggers: string[];
  keywords: string[];
  negative_icp: string[];
}

export interface Company {
  company_name: string;
  industry: string;
  location: string;
  website: string | null;
  address?: string | null;
  google_place_id?: string | null;
  source: string;
  google_categories: string[];
  website_text: string;
  embedding_score: number;
  rule_score: number;
  final_score: number;
}

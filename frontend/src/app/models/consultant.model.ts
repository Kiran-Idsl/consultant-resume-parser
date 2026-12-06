
export interface Consultant {
  consultantName: string | null;
  mobileNumber: string | null;
  age: number | null;
  email: string | null;
  technicalSkills: string[];
  state: string | null;
  education: string | null;
}

export interface ResumeParseResponse {
  message: string;
  data: Consultant;
}

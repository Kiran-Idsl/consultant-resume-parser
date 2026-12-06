
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { ResumeParseResponse } from '../models/consultant.model';

@Injectable({
  providedIn: 'root'
})
export class ResumeService {

  //private apiUrl = 'http://localhost:8000/api/resume/parse';
  private apiUrl = 'https://consultant-resume-parser-api.onrender.com/api/resume/parse';

  constructor(private http: HttpClient) {}

  parseResume(file: File): Observable<ResumeParseResponse> {

    const formData = new FormData();

    formData.append('file', file);

    return this.http.post<ResumeParseResponse>(
      this.apiUrl,
      formData
    );
  }
}

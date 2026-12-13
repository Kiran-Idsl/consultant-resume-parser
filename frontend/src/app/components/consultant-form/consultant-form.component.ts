
import { Component } from '@angular/core';

import {
  FormBuilder,
  FormGroup,
  Validators
} from '@angular/forms';

import { ResumeService } from '../../services/resume.service';

@Component({
  selector: 'app-consultant-form',
  templateUrl: './consultant-form.component.html',
  styleUrls: ['./consultant-form.component.css']
})
export class ConsultantFormComponent {

  consultantForm: FormGroup;

  selectedFile: File | null = null;

  isLoading = false;

  errorMessage = '';
  successMessage = '';

  constructor(
    private fb: FormBuilder,
    private resumeService: ResumeService
  ) {

    this.consultantForm = this.fb.group({

      consultantName: ['', Validators.required],

      mobileNumber: [
        '',
        [
          Validators.required,
          Validators.pattern(/^(?:\+[1-9]\d{7,14}|[0-9]{7,15})$/)
        ]
      ],

      age: [
        '',
        [
          Validators.min(18),
          Validators.max(100)
        ]
      ],

      email: [
        '',
        [
          Validators.required,
          Validators.email
        ]
      ],

      technicalSkills: ['', Validators.required],

      state: ['', Validators.required],

      education: ['', Validators.required]

    });
  }

  // Select Resume File
  onFileSelected(event: Event): void {

    const input = event.target as HTMLInputElement;

    this.errorMessage = '';
    this.successMessage = '';

    if (input.files && input.files.length > 0) {

      const file = input.files[0];

      const allowedExtensions = ['pdf', 'docx'];

      const extension = file.name
        .split('.')
        .pop()
        ?.toLowerCase();

      if (!extension || !allowedExtensions.includes(extension)) {

        this.errorMessage = 'Please select a PDF or DOCX file';

        this.selectedFile = null;
        input.value = '';

        return;
      }

      if (file.size > 5 * 1024 * 1024) {

        this.errorMessage = 'File size should not exceed 5 MB';

        this.selectedFile = null;
        input.value = '';

        return;
      }

      this.selectedFile = file;
    }
  }

  // Parse Resume and Automatically Fill Form
  parseResume(): void {

    if (!this.selectedFile) {

      this.errorMessage = 'Please upload a resume first';

      return;
    }

    this.isLoading = true;

    this.errorMessage = '';
    this.successMessage = '';

    this.resumeService.parseResume(this.selectedFile).subscribe({

      next: (response) => {

        const data = response.data;

        // Automatically populate Angular form
        this.consultantForm.patchValue({

          consultantName:
            data.consultantName ?? '',

          mobileNumber:
            data.mobileNumber ?? '',

          age:
            data.age ?? '',

          email:
            data.email ?? '',

          technicalSkills:
            data.technicalSkills?.join(', ') ?? '',

          state:
            data.state ?? '',

          education:
            data.education ?? ''

        });

        this.successMessage =
          'Resume parsed successfully! Fields populated.';

        this.isLoading = false;

        console.log('Extracted Data:', data);
      },

      error: (error) => {

  console.error('Resume parsing error:', error);

  if (error.status === 0) {
    this.errorMessage =
      'Unable to connect to server. Please check your internet connection.';
  }
  else if (error.status === 413) {
    this.errorMessage =
      'Resume file is too large. Please upload a smaller file.';
  }
  else if (error.status >= 500) {
    this.errorMessage =
      'Backend server error. Please try again later.';
  }
  else {
    this.errorMessage =
      error.error?.detail ||
      error.message ||
      'Unable to parse resume';
  }

  this.isLoading = false;
}

    });
  }

  // Submit Consultant Form
  submitForm(): void {

    if (this.consultantForm.valid) {

      console.log(
        'Consultant Details:',
        this.consultantForm.value
      );

      alert('Consultant details submitted successfully!');

    } else {

      this.consultantForm.markAllAsTouched();

      alert('Please enter all required details');

    }
  }

  // Reset Form
  resetForm(): void {

    this.consultantForm.reset();

    this.selectedFile = null;

    this.errorMessage = '';
    this.successMessage = '';
  }

}

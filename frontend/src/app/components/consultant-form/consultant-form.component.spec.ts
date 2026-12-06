import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ConsultantFormComponent } from './consultant-form.component';

describe('ConsultantFormComponent', () => {
  let component: ConsultantFormComponent;
  let fixture: ComponentFixture<ConsultantFormComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [ConsultantFormComponent]
    });
    fixture = TestBed.createComponent(ConsultantFormComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});

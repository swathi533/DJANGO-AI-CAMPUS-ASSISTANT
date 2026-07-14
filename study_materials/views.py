import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.db.models import Q
from .models import StudyMaterial
from .forms import StudyMaterialForm
from accounts.models import Department

@login_required
def material_list(request):
    materials = StudyMaterial.objects.all()
    
    # Filter variables
    selected_dept = request.GET.get('department', '')
    selected_sem = request.GET.get('semester', '')
    selected_type = request.GET.get('type', '')
    query = request.GET.get('q', '').strip()
    
    # Apply filters
    if selected_dept:
        materials = materials.filter(department_id=selected_dept)
    if selected_sem:
        materials = materials.filter(semester=selected_sem)
    if selected_type:
        materials = materials.filter(material_type=selected_type)
    if query:
        materials = materials.filter(Q(title__icontains=query) | Q(subject__icontains=query) | Q(description__icontains=query))
        
    paginator = Paginator(materials, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'departments': Department.objects.all(),
        'semesters': range(1, 9),
        'material_types': StudyMaterial.MATERIAL_TYPES,
        'selected_dept': int(selected_dept) if selected_dept and selected_dept.isdigit() else selected_dept,
        'selected_sem': int(selected_sem) if selected_sem and selected_sem.isdigit() else selected_sem,
        'selected_type': selected_type,
        'query': query
    }
    return render(request, 'study_materials/material_list.html', context)

@login_required
def material_upload(request):
    if request.user.role not in ['faculty', 'admin']:
        messages.error(request, "Permission denied. Only faculty or admin can upload study materials.")
        return redirect('study_materials:list')
        
    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()
            messages.success(request, "Study material uploaded successfully.")
            return redirect('study_materials:list')
        else:
            messages.error(request, "Upload failed. Please verify the form fields.")
    else:
        form = StudyMaterialForm()
    return render(request, 'study_materials/material_form.html', {'form': form})

@login_required
def material_detail(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    return render(request, 'study_materials/material_detail.html', {'material': material})

@login_required
def material_download(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    file_path = material.file.path
    if os.path.exists(file_path):
        material.downloads += 1
        material.save()
        return FileResponse(open(file_path, 'rb'), as_attachment=True)
    raise Http404("File does not exist")

@login_required
def material_delete(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    
    # Permission check: uploader or admin
    if request.user != material.uploaded_by and request.user.role != 'admin':
        messages.error(request, "Permission denied.")
        return redirect('study_materials:list')
        
    if request.method == 'POST':
        if material.file:
            if os.path.exists(material.file.path):
                os.remove(material.file.path)
        material.delete()
        messages.success(request, "Study material deleted successfully.")
    return redirect('study_materials:list')

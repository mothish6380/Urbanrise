package com.example.smartappartment.adapters;

import android.view.LayoutInflater;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemComplaintBinding;
import com.example.smartappartment.models.Complaint;

import java.util.ArrayList;
import java.util.List;

public class ComplaintAdapter extends RecyclerView.Adapter<ComplaintAdapter.ComplaintViewHolder> {

    private List<Complaint> complaintList = new ArrayList<>();

    public void setComplaints(List<Complaint> complaints) {
        this.complaintList = complaints;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public ComplaintViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemComplaintBinding binding = ItemComplaintBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        return new ComplaintViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull ComplaintViewHolder holder, int position) {
        Complaint complaint = complaintList.get(position);
        holder.binding.tvTitle.setText(complaint.getTitle());
        holder.binding.tvCategory.setText(complaint.getCategory());
        holder.binding.tvResidentInfo.setText("Unit " + complaint.getUnit() + " • " + complaint.getResident());
        holder.binding.tvSeverity.setText(complaint.getSeverity());
        holder.binding.tvStatus.setText(complaint.getStatus());
        holder.binding.tvDate.setText(complaint.getDate());
        
        String assignee = complaint.getAssignedStaff();
        if (assignee != null && !assignee.isEmpty()) {
            holder.binding.tvAssignee.setText("Assigned: " + assignee);
        } else {
            holder.binding.tvAssignee.setText("Assigned: Unassigned");
        }
    }

    @Override
    public int getItemCount() {
        return complaintList.size();
    }

    static class ComplaintViewHolder extends RecyclerView.ViewHolder {
        ItemComplaintBinding binding;

        ComplaintViewHolder(ItemComplaintBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}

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
        ItemComplaintBinding binding = ItemComplaintBinding.inflate(LayoutInflater.from(parent.getContext()), parent,
                false);
        return new ComplaintViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull ComplaintViewHolder holder, int position) {
        Complaint complaint = complaintList.get(position);
        holder.binding.tvTitle.setText(complaint.getCategory() + " Issue");
        holder.binding.tvCategory.setText(complaint.getCategory());
        holder.binding.tvResidentInfo.setText("Unit " + complaint.getApartmentNumber() + " • " + complaint.getName());
        holder.binding.tvSeverity.setText("Medium"); // Default severity
        holder.binding.tvStatus.setText(complaint.getStatus());
        holder.binding.tvDate.setText(complaint.getCreatedAt());

        holder.binding.tvAssignee.setText("Assigned: Unassigned");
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

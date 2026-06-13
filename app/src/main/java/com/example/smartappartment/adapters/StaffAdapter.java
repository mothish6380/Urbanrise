package com.example.smartappartment.adapters;

import android.view.LayoutInflater;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemStaffBinding;
import com.example.smartappartment.models.Staff;

import java.util.ArrayList;
import java.util.List;

public class StaffAdapter extends RecyclerView.Adapter<StaffAdapter.StaffViewHolder> {

    private List<Staff> staffList = new ArrayList<>();

    public void setStaffList(List<Staff> staffList) {
        this.staffList = staffList;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public StaffViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemStaffBinding binding = ItemStaffBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        return new StaffViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull StaffViewHolder holder, int position) {
        Staff staff = staffList.get(position);
        holder.binding.tvName.setText(staff.getName());
        holder.binding.tvEmpId.setText(staff.getEmpId() != null ? staff.getEmpId() : "EMP-" + staff.getId());
        holder.binding.tvRole.setText(staff.getRole());
    }

    @Override
    public int getItemCount() {
        return staffList.size();
    }

    static class StaffViewHolder extends RecyclerView.ViewHolder {
        ItemStaffBinding binding;

        StaffViewHolder(ItemStaffBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}

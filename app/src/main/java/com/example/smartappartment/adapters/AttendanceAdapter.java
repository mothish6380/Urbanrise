package com.example.smartappartment.adapters;

import android.graphics.Color;
import android.view.LayoutInflater;
import android.view.ViewGroup;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemAttendanceBinding;
import com.example.smartappartment.models.Staff;

import java.util.ArrayList;
import java.util.List;

public class AttendanceAdapter extends RecyclerView.Adapter<AttendanceAdapter.AttendanceViewHolder> {

    private List<Staff> staffList = new ArrayList<>();
    private OnItemClickListener listener;

    public interface OnItemClickListener {
        void onItemClick(Staff staff);
    }

    public void setOnItemClickListener(OnItemClickListener listener) {
        this.listener = listener;
    }

    public void setStaffList(List<Staff> staffList) {
        this.staffList = staffList;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public AttendanceViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemAttendanceBinding binding = ItemAttendanceBinding.inflate(
                LayoutInflater.from(parent.getContext()), parent, false);
        return new AttendanceViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull AttendanceViewHolder holder, int position) {
        Staff staff = staffList.get(position);

        holder.binding.tvName.setText(staff.getName() != null ? staff.getName() : "Unknown");
        holder.binding.tvEmpId.setText(staff.getEmpId() != null ? staff.getEmpId() : "EMP-" + staff.getId());
        holder.binding.tvRole.setText(staff.getRole() != null ? staff.getRole() : "--");
        holder.binding.tvCategory.setText(staff.getCategory() != null ? staff.getCategory() : "--");

        String status = staff.getStatus();
        if (status == null)
            status = "Unknown";
        holder.binding.tvStatus.setText(status);

        if (status.equals("On Duty")) {
            holder.binding.tvStatus.setBackgroundColor(Color.parseColor("#1A4ADE4A"));
            holder.binding.tvStatus.setTextColor(Color.parseColor("#4ADE80"));
        } else {
            holder.binding.tvStatus.setBackgroundColor(Color.parseColor("#1AF87171"));
            holder.binding.tvStatus.setTextColor(Color.parseColor("#F87171"));
        }

        String inTime = staff.getInTime();
        String outTime = staff.getOutTime();
        String dutyHours = staff.getDutyHours();

        holder.binding.tvInTime.setText("In: " + (inTime != null && !inTime.isEmpty() ? inTime : "--"));
        holder.binding.tvOutTime.setText("Out: " + (outTime != null && !outTime.isEmpty() ? outTime : "--"));
        holder.binding.tvDutyHours.setText("Hours: " + (dutyHours != null && !dutyHours.isEmpty() ? dutyHours : "--"));

        holder.itemView.setOnClickListener(v -> {
            if (listener != null) {
                listener.onItemClick(staff);
            }
        });
    }

    @Override
    public int getItemCount() {
        return staffList.size();
    }

    static class AttendanceViewHolder extends RecyclerView.ViewHolder {
        ItemAttendanceBinding binding;

        AttendanceViewHolder(ItemAttendanceBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}

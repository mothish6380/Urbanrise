package com.example.smartappartment.adapters;

import android.view.LayoutInflater;
import android.view.ViewGroup;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;

import com.example.smartappartment.databinding.ItemBlockBinding;
import com.example.smartappartment.models.Block;

import java.util.ArrayList;
import java.util.List;

public class BlockAdapter extends RecyclerView.Adapter<BlockAdapter.BlockViewHolder> {

    private List<Block> blockList = new ArrayList<>();

    public void setBlocks(List<Block> blocks) {
        this.blockList = blocks;
        notifyDataSetChanged();
    }

    @NonNull
    @Override
    public BlockViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        ItemBlockBinding binding = ItemBlockBinding.inflate(LayoutInflater.from(parent.getContext()), parent, false);
        return new BlockViewHolder(binding);
    }

    @Override
    public void onBindViewHolder(@NonNull BlockViewHolder holder, int position) {
        Block block = blockList.get(position);
        holder.binding.tvName.setText(block.getName() != null ? block.getName() : block.getId());
        holder.binding.tvUnits.setText(block.getUnits() + " Total Units");
        holder.binding.tvStatus.setText(block.getStatus() != null ? block.getStatus() : "Good");

        holder.itemView.setOnClickListener(v -> {
            android.content.Intent intent = new android.content.Intent(v.getContext(),
                    com.example.smartappartment.BlockDetailsActivity.class);
            intent.putExtra("block_id", block.getId());
            intent.putExtra("block_name", block.getName());
            v.getContext().startActivity(intent);
        });
    }

    @Override
    public int getItemCount() {
        return blockList.size();
    }

    static class BlockViewHolder extends RecyclerView.ViewHolder {
        ItemBlockBinding binding;

        BlockViewHolder(ItemBlockBinding binding) {
            super(binding.getRoot());
            this.binding = binding;
        }
    }
}

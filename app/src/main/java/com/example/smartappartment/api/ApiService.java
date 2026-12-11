package com.example.smartappartment.api;

import com.example.smartappartment.models.Block;
import com.example.smartappartment.models.Complaint;
import com.example.smartappartment.models.GenericResponse;
import com.example.smartappartment.models.GuestPass;
import com.example.smartappartment.models.House;
import com.example.smartappartment.models.LoginResponse;
import com.example.smartappartment.models.OtpRequest;
import com.example.smartappartment.models.Staff;

import java.util.List;

import retrofit2.Call;
import retrofit2.http.Body;
import retrofit2.http.DELETE;
import retrofit2.http.GET;
import retrofit2.http.POST;
import retrofit2.http.PUT;
import retrofit2.http.Path;
import retrofit2.http.Query;

public interface ApiService {

    // Auth
    @POST("api/send-otp")
    Call<GenericResponse> sendOtp(@Body OtpRequest request);

    @POST("api/verify-otp")
    Call<LoginResponse> verifyOtp(@Body OtpRequest request);

    // Blocks
    @GET("api/blocks")
    Call<List<Block>> getBlocks();

    @GET("api/blocks/{bid}/houses")
    Call<List<House>> getBlockHouses(@Path("bid") String bid);

    @PUT("api/houses/{hid}")
    Call<House> updateHouse(@Path("hid") String hid, @Body House house);

    // Staff
    @GET("api/staff")
    Call<List<Staff>> getStaff();

    @GET("api/staff")
    Call<List<Staff>> getStaffByCategoryAndDate(@Query("category") String category, @Query("date") String date);

    @GET("api/staff")
    Call<List<Staff>> getStaffByDate(@Query("date") String date);

    @POST("api/staff")
    Call<Staff> createStaff(@Body Staff staff);

    @PUT("api/staff/{id}")
    Call<Staff> updateStaff(@Path("id") int id, @Body Staff staff);

    // Guest Passes
    @GET("api/guests")
    Call<List<GuestPass>> getGuestPasses();

    @POST("api/guests")
    Call<GuestPass> createGuestPass(@Body GuestPass pass);

    // Complaints
    @GET("api/complaints")
    Call<List<Complaint>> getComplaints();

    @POST("api/complaints")
    Call<Complaint> createComplaint(@Body Complaint complaint);

    @PUT("api/complaints/{id}")
    Call<Complaint> updateComplaint(@Path("id") String id, @Body Complaint complaint);

    @DELETE("api/complaints/{id}")
    Call<GenericResponse> deleteComplaint(@Path("id") String id);
}

package com.example.smartappartment.api;

import android.content.Context;

import com.example.smartappartment.utils.SessionManager;

import java.io.IOException;

import okhttp3.Interceptor;
import okhttp3.Request;
import okhttp3.Response;

public class TokenInterceptor implements Interceptor {
    private SessionManager sessionManager;

    public TokenInterceptor(Context context) {
        this.sessionManager = new SessionManager(context);
    }

    @Override
    public Response intercept(Chain chain) throws IOException {
        Request originalRequest = chain.request();
        
        // Don't add token to endpoints that don't require it (e.g., login/otp)
        if (originalRequest.url().encodedPath().contains("/send-otp") || 
            originalRequest.url().encodedPath().contains("/verify-otp") ||
            (originalRequest.url().encodedPath().contains("/complaints") && originalRequest.method().equals("POST"))) {
            return chain.proceed(originalRequest);
        }

        String token = sessionManager.getAuthToken();

        if (token != null && !token.isEmpty()) {
            Request newRequest = originalRequest.newBuilder()
                    .header("Authorization", "Bearer " + token)
                    .build();
            return chain.proceed(newRequest);
        }

        return chain.proceed(originalRequest);
    }
}

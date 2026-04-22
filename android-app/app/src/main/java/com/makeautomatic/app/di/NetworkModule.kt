package com.makeautomatic.app.di

import android.content.Context
import androidx.datastore.preferences.preferencesDataStore
import androidx.room.Room
import com.jakewharton.retrofit2.converter.kotlinx.serialization.asConverterFactory
import com.makeautomatic.app.core.config.AppConfig
import com.makeautomatic.app.data.api.AuthInterceptor
import com.makeautomatic.app.data.api.MakeAutomaticApi
import com.makeautomatic.app.data.local.MakeAutomaticDatabase
import com.makeautomatic.app.data.local.SessionStore
import com.makeautomatic.app.data.repository.AuthRepositoryImpl
import com.makeautomatic.app.data.repository.DeviceRepositoryImpl
import com.makeautomatic.app.data.repository.LabRepositoryImpl
import com.makeautomatic.app.data.repository.TicketRepositoryImpl
import com.makeautomatic.app.domain.repository.AuthRepository
import com.makeautomatic.app.domain.repository.DeviceRepository
import com.makeautomatic.app.domain.repository.LabRepository
import com.makeautomatic.app.domain.repository.TicketRepository
import dagger.Binds
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import kotlinx.serialization.ExperimentalSerializationApi
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import javax.inject.Singleton

private val Context.sessionDataStore by preferencesDataStore(name = "makea_session")

@Module
@InstallIn(SingletonComponent::class)
object AppModule {
    @Provides
    @Singleton
    fun provideSessionStore(@ApplicationContext context: Context): SessionStore = SessionStore(context.sessionDataStore)

    @Provides
    @Singleton
    @OptIn(ExperimentalSerializationApi::class)
    fun provideJson(): Json = Json {
        ignoreUnknownKeys = true
        explicitNulls = false
    }

    @Provides
    @Singleton
    fun provideOkHttp(sessionStore: SessionStore, json: Json): OkHttpClient {
        val logger = HttpLoggingInterceptor().apply { level = HttpLoggingInterceptor.Level.BASIC }
        return OkHttpClient.Builder()
            .addInterceptor(AuthInterceptor(sessionStore, json))
            .addInterceptor(logger)
            .build()
    }

    @Provides
    @Singleton
    fun provideRetrofit(okHttpClient: OkHttpClient, json: Json): Retrofit {
        return Retrofit.Builder()
            .baseUrl(AppConfig.apiBaseUrl)
            .client(okHttpClient)
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build()
    }

    @Provides
    @Singleton
    fun provideApi(retrofit: Retrofit): MakeAutomaticApi = retrofit.create(MakeAutomaticApi::class.java)

    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): MakeAutomaticDatabase {
        return Room.databaseBuilder(context, MakeAutomaticDatabase::class.java, "makea_local.db").build()
    }
}

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {
    @Binds
    abstract fun bindAuthRepository(impl: AuthRepositoryImpl): AuthRepository

    @Binds
    abstract fun bindDeviceRepository(impl: DeviceRepositoryImpl): DeviceRepository

    @Binds
    abstract fun bindLabRepository(impl: LabRepositoryImpl): LabRepository

    @Binds
    abstract fun bindTicketRepository(impl: TicketRepositoryImpl): TicketRepository
}

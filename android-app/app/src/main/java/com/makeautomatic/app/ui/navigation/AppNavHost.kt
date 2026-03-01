package com.makeautomatic.app.ui.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.makeautomatic.app.core.utils.UiState
import com.makeautomatic.app.ui.auth.AuthViewModel
import com.makeautomatic.app.ui.auth.LoginScreen
import com.makeautomatic.app.ui.dashboard.DashboardScreen
import com.makeautomatic.app.ui.devices.DeviceDetailScreen
import com.makeautomatic.app.ui.devices.DevicesScreen
import com.makeautomatic.app.ui.lab.LabTestsScreen
import com.makeautomatic.app.ui.settings.SettingsScreen
import com.makeautomatic.app.ui.tickets.TicketsScreen

private data class NavItem(val route: String, val label: String)

@Composable
fun AppNavHost(authViewModel: AuthViewModel) {
    val navController = rememberNavController()
    val authState by authViewModel.loginState.collectAsState()

    val navItems = remember {
        listOf(
            NavItem(NavRoutes.Dashboard, "Dashboard"),
            NavItem(NavRoutes.Devices, "Devices"),
            NavItem(NavRoutes.Lab, "Lab"),
            NavItem(NavRoutes.Tickets, "Tickets"),
            NavItem(NavRoutes.Settings, "Settings"),
        )
    }

    val currentBackStack by navController.currentBackStackEntryAsState()
    val currentRoute = currentBackStack?.destination?.route
    val showBottomBar = currentRoute != NavRoutes.Login && currentRoute != "${NavRoutes.DeviceDetail}/{deviceId}"

    if (authState is UiState.Success<*>) {
        if (currentRoute == NavRoutes.Login) {
            navController.navigate(NavRoutes.Dashboard) {
                popUpTo(NavRoutes.Login) { inclusive = true }
            }
        }
    }

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar {
                    navItems.forEach { item ->
                        NavigationBarItem(
                            selected = currentRoute == item.route,
                            onClick = {
                                navController.navigate(item.route) {
                                    popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                    launchSingleTop = true
                                    restoreState = true
                                }
                            },
                            icon = { Text(item.label.take(1)) },
                            label = { Text(item.label) },
                        )
                    }
                }
            }
        },
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = NavRoutes.Login,
            modifier = Modifier.padding(padding),
        ) {
            composable(NavRoutes.Login) {
                LoginScreen(
                    state = authState,
                    onLogin = authViewModel::login,
                )
            }
            composable(NavRoutes.Dashboard) { DashboardScreen() }
            composable(NavRoutes.Devices) {
                DevicesScreen(onDeviceSelected = { navController.navigate("${NavRoutes.DeviceDetail}/$it") })
            }
            composable(
                route = "${NavRoutes.DeviceDetail}/{deviceId}",
                arguments = listOf(navArgument("deviceId") { type = NavType.StringType }),
            ) { entry ->
                DeviceDetailScreen(deviceId = entry.arguments?.getString("deviceId").orEmpty())
            }
            composable(NavRoutes.Lab) { LabTestsScreen() }
            composable(NavRoutes.Tickets) { TicketsScreen() }
            composable(NavRoutes.Settings) {
                SettingsScreen(onLogout = {
                    authViewModel.logout()
                    navController.navigate(NavRoutes.Login) {
                        popUpTo(0) { inclusive = true }
                    }
                })
            }
        }
    }
}

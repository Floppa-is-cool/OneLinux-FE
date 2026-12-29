static int hardware(VkPhysicalDevice pd) {
    VkPhysicalDeviceDriverProperties driver = {.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES};
    VkPhysicalDeviceProperties2 prop = {.sType=VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2,.pNext=&driver};
    vkGetPhysicalDeviceProperties2(pd,&prop);
    printf("OE_GPU %s %04x driver=%s %s\n",prop.properties.deviceName,prop.properties.deviceID,driver.driverName,driver.driverInfo);
    return driver.driverID==VK_DRIVER_ID_MESA_RADV && prop.properties.deviceType!=VK_PHYSICAL_DEVICE_TYPE_CPU &&
           (strcasestr(prop.properties.deviceName,"RADV TITAN") || (strcasestr(prop.properties.deviceName,"Xclipse") && strstr(prop.properties.deviceName,"540")));
}

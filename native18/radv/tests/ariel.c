// Build-host fixture only. Stop at vkCreateDevice without creating a real device.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vulkan/vulkan.h>
#include "renderer.h"

VkResult vkCreateInstance(const VkInstanceCreateInfo *i,const VkAllocationCallbacks *a,VkInstance *out) {
    *out=(VkInstance)1;
    return VK_SUCCESS;
}
VkResult vkEnumeratePhysicalDevices(VkInstance i,uint32_t *count,VkPhysicalDevice *out) {
    *count=1;
    *out=(VkPhysicalDevice)2;
    return VK_SUCCESS;
}
void vkGetPhysicalDeviceProperties2(VkPhysicalDevice d,VkPhysicalDeviceProperties2 *p) {
    VkPhysicalDeviceDriverProperties *driver=p->pNext;
    driver->driverID=getenv("BAD_DRIVER") ? VK_DRIVER_ID_MESA_LLVMPIPE : VK_DRIVER_ID_MESA_RADV;
    strcpy(driver->driverName,"radv");
    strcpy(driver->driverInfo,"Mesa 27.0.0-devel-lto (git-1fb017bd6f)");
    p->properties.deviceType=getenv("CPU") ? VK_PHYSICAL_DEVICE_TYPE_CPU : VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU;
    p->properties.deviceID=getenv("BAD_REV") ? 0x02300101 : 0x02300100;
    p->properties.vendorID=0x144d;
    strcpy(p->properties.deviceName,"AMD Radeon Graphics (RADV ARIEL)");
}
void vkGetPhysicalDeviceQueueFamilyProperties(VkPhysicalDevice d,uint32_t *count,VkQueueFamilyProperties *q) {
    *count=getenv("SHARED_ONLY") ? 1 : 2;
    if (!q) return;
    q[0]=(VkQueueFamilyProperties){.queueCount=1,.queueFlags=VK_QUEUE_GRAPHICS_BIT|VK_QUEUE_COMPUTE_BIT};
    if (*count==2) q[1]=(VkQueueFamilyProperties){.queueCount=1,.queueFlags=VK_QUEUE_COMPUTE_BIT};
}
VkResult vkCreateDevice(VkPhysicalDevice d,const VkDeviceCreateInfo *info,
                        const VkAllocationCallbacks *a,VkDevice *out) {
    if (!zink_radv("zink Vulkan 1.4(AMD Radeon Graphics (RADV ARIEL))") ||
        zink_radv("zink RADV ARIEL llvmpipe") || zink_radv("zink RADV ARIEL lavapipe") ||
        zink_radv("zink RADV OTHER") || zink_radv("RADV ARIEL")) exit(90);
    printf("MOCK vkCreateDevice queue=%u\n",info->pQueueCreateInfos[0].queueFamilyIndex);
    exit(0);
}

class Solution {
    public int pivotIndex(int[] nums) {
        
       int arr[]=new int[nums.length];
       int arr1[]=new int[nums.length];
       if(nums.length>=0){
       arr[0]=nums[0];
       arr1[nums.length-1]=nums[nums.length-1];
       }
       for(int i=1;i<nums.length;i++){
        arr[i]=arr[i-1]+nums[i];
       }
       for(int i=nums.length-2;i>=0;i--){
       arr1[i]=arr1[i+1]+nums[i];
     }
     for(int i=0;i<nums.length;i++){
        if(arr[i]==arr1[i])
        return i;
     }
     return-1;
    }
}

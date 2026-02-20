class Solution {
    public int subarraySum(int[] nums, int k) {
      int[] pre=new int[nums.length];
      if(nums.length>=0)
      pre[0]=nums[0];
      for(int i=1;i<nums.length;i++){
        pre[i]=nums[i]+pre[i-1];

      }
     
      int count=0;
      int i=0;
      int j=0;
      while( i<pre.length){
        j=i+1;
        if(pre[i]==k)
        count++;
        while( j<pre.length){
            if(pre[j]-pre[i]==k)
            count++;
            j++;

        }
        i++;
      }
      return count;
    }
}

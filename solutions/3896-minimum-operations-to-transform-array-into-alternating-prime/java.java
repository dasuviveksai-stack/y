class Solution {
    Boolean isPrime(int n){
        if(n<=1){
            return false;
        }
        if(n<=3){
            return true;
        }
        if(n%2==0||n%3==0){
            return false;
        }
         for (int i = 5; i * i <= n; i = i + 6) {
        if (n % i == 0 || n % (i + 2) == 0)
            return false;
    }
    return true;
    }
    public int minOperations(int[] nums) {
        int k=0;
        for(int i=0;i<nums.length;i++){
            while(i%2==0&&isPrime(nums[i])==false){
                nums[i]++;
                k++;
            }
            while(i%2==1&&isPrime(nums[i])==true){
                nums[i]++;
                k++;
            }
        }
        return k;
    }
}

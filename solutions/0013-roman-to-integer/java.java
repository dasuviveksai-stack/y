class Solution {
    public int romanToInt(String s) {
        int[] arr=new int[s.length()];
        int n=s.length();
        for(int i=0;i<n;i++){
            char a=s.charAt(i);
            System.out.print(a);
            switch (a){
                case 'I':
                arr[i]=1;
                break;
                case 'V':
                arr[i]=5;
                break;
                case 'X':
                arr[i]=10;
                break;
                case 'L':
                arr[i]=50;
                break;
                case 'C':
                arr[i]=100;
                break;
                case 'D':
                arr[i]=500;
                break;
                case 'M':
                arr[i]=1000;
                break;

            }

        }
        System.out.print(Arrays.toString(arr));
        int sum=0;
        for(int i=0;i<n-1;i++){
            if(arr[i]<arr[i+1])
            sum=sum-arr[i];
            else
            sum+=arr[i];
        }
        sum+=arr[n-1];
        return sum;
    }
}

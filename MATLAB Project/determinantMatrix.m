% =========================
% matrix/determinantMatrix.m
% =========================

function [result,summary] = determinantMatrix(A)

[r,c] = size(A);

if r ~= c
    error('Matrix must be square');
end

n = r;

if n == 2

    result = ...
        (A(1,1)*A(2,2)) - ...
        (A(1,2)*A(2,1));

    summary = ...
        '2x2 determinant solved using standard formula';

elseif n == 3

    positive = ...
        A(1,1)*A(2,2)*A(3,3) + ...
        A(1,2)*A(2,3)*A(3,1) + ...
        A(1,3)*A(2,1)*A(3,2);

    negative = ...
        A(1,3)*A(2,2)*A(3,1) + ...
        A(1,1)*A(2,3)*A(3,2) + ...
        A(1,2)*A(2,1)*A(3,3);

    result = positive - negative;

    summary = ...
        '3x3 determinant solved using Sarrus Rule';

else

    result = detRecursive(A);

    summary = ...
        'Higher order determinant solved using recursive cofactor expansion';

end

end

function d = detRecursive(M)

n = size(M,1);

if n == 2

    d = M(1,1)*M(2,2) - ...
        M(1,2)*M(2,1);

else

    d = 0;

    for j = 1:n

        minor = M(2:end,[1:j-1 j+1:end]);

        d = d + ...
            ((-1)^(1+j))*M(1,j)*detRecursive(minor);

    end

end

end


SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

CREATE TABLE City (
    IDCity INT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL
);

CREATE TABLE Category (
    IDCate INT PRIMARY KEY,
    NameCate VARCHAR(100) NOT NULL,
    Value VARCHAR(255)
);

CREATE TABLE Store (
    IdStore INT NOT NULL,
    Name VARCHAR(255) NOT NULL,
    Address VARCHAR(255),
    Phone VARCHAR(20),
    TotalReview INT DEFAULT 0,
    TotalView INT DEFAULT 0,
    TotalCheckins INT DEFAULT 0,
    TotalFavourite INT DEFAULT 0,
    AvgRating VARCHAR(10),
    Latitude DECIMAL(10,6),
    Longitude DECIMAL(10,6),
    PictureCount INT DEFAULT 0,
    Status VARCHAR(50),
    IDCity INT NOT NULL,
    IDCate INT NOT NULL,
    UpdatedAt DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    PRIMARY KEY (IdStore, IDCity, IDCate),
    FOREIGN KEY (IDCity) REFERENCES City(IDCity),
    FOREIGN KEY (IDCate) REFERENCES Category(IDCate)
);

INSERT INTO Category (IDCate, NameCate, value) VALUES
(5, 'Karaoke', 'karaoke'),
(8, 'Billiards', 'billiards'),
(13, 'Rạp chiếu phim', 'rap-chieu-phim'),
(23, 'Sân khấu', 'san-khau'),
(25, 'Khu chơi Game', 'khu-vui-choi');

INSERT INTO City (IDCity, Name) VALUES
(217, 'TP. HCM'),
(218, 'Hà Nội'),
(219, 'Đà Nẵng'),
(221, 'Cần Thơ'),
(248, 'Khánh Hoà'),
(223, 'Vũng Tàu'),
(220, 'Hải Phòng'),
(233, 'Bình Thuận'),
(254, 'Lâm Đồng'),
(256, 'Nam Định'),
(274, 'Tiền Giang'),
(460, 'Phú Quốc'),
(250, 'Kon Tum'),
(222, 'Đồng Nai'),
(265, 'Quảng Ninh'),
(273, 'Huế'),
(263, 'Quảng Nam'),
(253, 'Lào Cai'),
(257, 'Nghệ An'),
(230, 'Bình Dương'),
(255, 'Long An'),
(238, 'Điện Biên'),
(231, 'Bình Định'),
(236, 'Đắk Lắk'),
(272, 'Thanh Hoá'),
(228, 'Bắc Ninh'),
(224, 'An Giang'),
(261, 'Phú Yên'),
(271, 'Thái Nguyên'),
(249, 'Kiên Giang'),
(264, 'Quảng Ngãi'),
(269, 'Tây Ninh'),
(240, 'Gia Lai'),
(244, 'Hải Dương'),
(277, 'Vĩnh Long'),
(239, 'Đồng Tháp'),
(232, 'Bình Phước'),
(234, 'Cà Mau'),
(262, 'Quảng Bình'),
(229, 'Bến Tre'),
(266, 'Quảng Trị'),
(246, 'Hòa Bình'),
(278, 'Vĩnh Phúc'),
(267, 'Sóc Trăng'),
(275, 'Trà Vinh'),
(270, 'Thái Bình'),
(259, 'Ninh Thuận'),
(258, 'Ninh Bình'),
(227, 'Bắc Giang'),
(225, 'Bạc Liêu'),
(247, 'Hưng Yên'),
(243, 'Hà Tĩnh'),
(260, 'Phú Thọ'),
(245, 'Hậu Giang'),
(268, 'Sơn La'),
(252, 'Lạng Sơn'),
(237, 'Đắk Nông'),
(242, 'Hà Nam'),
(241, 'Hà Giang'),
(276, 'Tuyên Quang'),
(279, 'Yên Bái'),
(235, 'Cao Bằng'),
(226, 'Bắc Kạn'),
(251, 'Lai Châu');
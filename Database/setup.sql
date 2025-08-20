drop table if exists users cascade;
drop table if exists doctors cascade;
drop table if exists xrays cascade;
drop table if exists patient_data cascade;
drop table if exists patient cascade;
drop table if exists healthcare_provider cascade;
drop table if exists user_auth cascade;

create table users (
	user_id int,
	first_name varchar(50)
		constraint users_first_name_NN not null,
	last_name varchar(50),
	date_of_birth date
		constraint users_DOB_NN not null
		constraint users_dob_future_Check check (date_of_birth <= CURRENT_DATE),
	address varchar(255),
	doctor boolean
		default false,
	patient boolean
		default false,
	email varchar(255)
		constraint users_email_NN not null
		constraint users_email_unique unique,

	--PK
	constraint users_PK primary key (user_id)
	-- FK
);

create table user_auth(
	auth_id serial,
	user_id int
		constraint userAuth_userID_NN not null,
	username varchar(100)
		constraint userAuth_UN_NN not null
		constraint userAuth_UN_unqiue unique,
	email varchar(255)
		constraint userAuth_email_NN not null
		constraint userAuth_email_unique unique,
	password_hash text
		constraint userAuth_passHash_NN not null,
	password_salt text
		constraint userAuth_passSalt_NN not null,
	created timestamp
		default CURRENT_TIMESTAMP,
	last_login timestamp,
	failed_logins int
		default 0,

	--PK
	constraint userAuth_PK primary key (auth_id),
	--FK
	constraint userAuth_userID_FK
		foreign key (user_id) references users(user_id)
);

create table healthcare_provider (
	healthcare_ID serial,
	healthcare_name varchar(50)
		constraint healthcare_name_NN not null ,
	healthcare_address varchar(100)
		constraint healthcare_address_NN not null,
	healthcare_phone varchar(20)
		constraint heathcare_phone_NN not null,

	--PK
	constraint healthCare_provider_PK primary key (healthcare_id)


);

create table doctors (
	user_id int,
	heathcare_provider integer
		constraint doctor_heathcare_provider_NN not null,
	role varchar(50),

	--PK
	constraint doctors_PK primary key (user_id),
	--FK
	constraint doctors_user_id_FK
		foreign key (user_id) references users(user_id),

	constraint doctors_heathCare_provider_FK
		foreign key (heathcare_provider) references healthcare_provider(healthcare_ID)

);




